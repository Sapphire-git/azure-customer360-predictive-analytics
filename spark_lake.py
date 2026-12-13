"""Optional native path. Supply a local Spark session with preinstalled Delta jars."""
from pathlib import Path
from bronze import read_batch


def bronze_delta(spark, root, lake, batch):
    from delta.tables import DeltaTable
    from pyspark.sql import functions as f
    import json
    import hashlib
    digest = hashlib.sha256((root/"manifest.json").read_bytes()).hexdigest()
    records = [(batch,digest,name,n,raw,json.dumps(errors))
               for name,n,raw,errors in read_batch(root)]
    df = spark.createDataFrame(records,
        "batch string,digest string,feed string,line long,payload binary,issues string")
    path = str(Path(lake)/"bronze")
    df = df.withColumn("loaded",f.current_timestamp())
    if not DeltaTable.isDeltaTable(spark,path):
        df.write.format("delta").mode("error").save(path)
    else:
        target = DeltaTable.forPath(spark,path)
        if target.toDF().filter((f.col("batch")==batch)&(f.col("digest")!=digest)).take(1):
            raise ValueError("batch collision")
        (target.alias("t").merge(df.alias("s"),
         "t.batch=s.batch AND t.feed=s.feed AND t.line=s.line")
         .whenNotMatchedInsertAll().execute())
    return spark.read.format("delta").load(path)


def silver_frame(raw, cutoff):
    from pyspark.sql import functions as f, Window
    col = f.col
    visible = raw.filter(col("issues")=="[]").withColumn("body",col("payload").cast("string"))
    for name in ("id","day","available","source","email"):
        visible = visible.withColumn(name,f.get_json_object("body","$."+name))
    visible = visible.filter((col("available")<=cutoff)&(col("day")<=cutoff))
    keys = Window.partitionBy("feed","id")
    latest = visible.withColumn("last",f.max("available").over(keys)).filter(col("last")==col("available"))
    if latest.groupBy("feed","id").agg(f.countDistinct("body").alias("n")).filter("n>1").take(1):
        raise ValueError("ambiguous revision")
    return (latest.select("feed","id","source","day","available","body",
            f.lower(f.trim("email")).alias("email")).dropDuplicates(["feed","id"]))


def merge_snapshot(spark, frame, lake, cutoff):
    from delta.tables import DeltaTable
    from datetime import date
    path = str(Path(lake)/"silver"/date.fromisoformat(cutoff).isoformat())
    if not DeltaTable.isDeltaTable(spark,path):
        frame.write.format("delta").mode("error").save(path)
    else:
        (DeltaTable.forPath(spark,path).alias("t").merge(frame.alias("s"),
         "t.feed=s.feed AND t.id=s.id").whenMatchedUpdateAll(condition="s.available>t.available")
         .whenNotMatchedInsertAll().execute())
    return spark.read.format("delta").load(path)
