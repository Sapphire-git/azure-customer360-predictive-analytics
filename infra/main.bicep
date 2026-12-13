// Design-only Azure topology. This repository contains no deployment command.
targetScope = 'resourceGroup'

@allowed(['dev', 'prod'])
param environment string
param location string = resourceGroup().location
param deploy bool = false

var suffix = uniqueString(resourceGroup().id, environment)

resource lake 'Microsoft.Storage/storageAccounts@2023-05-01' = if (deploy) {
  name: 'stc360\${environment}\${suffix}'
  location: location
  sku: { name: 'Standard_LRS' }
  kind: 'StorageV2'
  properties: {
    isHnsEnabled: true
    allowBlobPublicAccess: false
    minimumTlsVersion: 'TLS1_2'
    publicNetworkAccess: 'Disabled'
  }
}

resource factory 'Microsoft.DataFactory/factories@2018-06-01' = if (deploy) {
  name: 'adf-c360-\${environment}-\${suffix}'
  location: location
  identity: { type: 'SystemAssigned' }
  properties: { publicNetworkAccess: 'Disabled' }
}

output deploymentEnabled bool = deploy
output lakeName string = deploy ? lake.name : 'disabled'
output factoryName string = deploy ? factory.name : 'disabled'
