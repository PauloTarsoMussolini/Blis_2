# Apaga tudo o que a demo criou na AWS (pilha, bucket da página e bucket de artefatos).
# Uso: ./destroy.ps1
param([string]$Perfil = 'hacka', [string]$Regiao = 'us-east-1', [string]$Pilha = 'hacka-blis-demo')
$ErrorActionPreference = 'Stop'
$aws = 'C:\Program Files\Amazon\AWSCLIV2\aws.exe'
$base = @('--profile', $Perfil, '--region', $Regiao)
$conta = (& $aws sts get-caller-identity --query Account --output text @base).Trim()

$bucket = (& $aws cloudformation describe-stacks --stack-name $Pilha --query "Stacks[0].Outputs[?OutputKey=='Bucket'].OutputValue" --output text @base 2>$null)
if ($bucket -and $bucket -ne 'None') { & $aws s3 rm "s3://$bucket" --recursive --only-show-errors @base }
& $aws cloudformation delete-stack --stack-name $Pilha @base
Write-Host 'Apagando a pilha (o CloudFront leva alguns minutos)...'
& $aws cloudformation wait stack-delete-complete --stack-name $Pilha @base

$artefatos = "hacka-blis-artefatos-$conta"
& $aws s3 rb "s3://$artefatos" --force @base 2>$null
Write-Host 'Recursos da demo apagados.'
