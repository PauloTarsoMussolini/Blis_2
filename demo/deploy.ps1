# Cria ou atualiza a demo na AWS e publica a página.
# Uso: ./deploy.ps1            (gera uma chave da demo na primeira vez e guarda em chave_demo.txt)
#      ./deploy.ps1 -SoSite    (só republica os arquivos da página)
param([switch]$SoSite, [string]$Perfil = 'hacka', [string]$Regiao = 'us-east-1', [string]$Pilha = 'hacka-blis-demo')
$ErrorActionPreference = 'Stop'
$aws = 'C:\Program Files\Amazon\AWSCLIV2\aws.exe'
$base = @('--profile', $Perfil, '--region', $Regiao)
$raiz = $PSScriptRoot
function Invoke-Aws { & $aws @args @base; if ($LASTEXITCODE -ne 0) { throw "aws $($args[0]) $($args[1]) falhou" } }

$conta = (Invoke-Aws sts get-caller-identity --query Account --output text).Trim()
Write-Host "Conta $conta, região $Regiao, pilha $Pilha"

if (-not $SoSite) {
  $arqChave = Join-Path $raiz 'chave_demo.txt'
  if (-not (Test-Path $arqChave)) {
    $bytes = New-Object byte[] 18; [Security.Cryptography.RandomNumberGenerator]::Fill($bytes)
    [Convert]::ToBase64String($bytes).Replace('+', 'x').Replace('/', 'y') | Set-Content -NoNewline -Encoding ascii $arqChave
    Write-Host "Chave da demo criada em $arqChave"
  }
  $chave = (Get-Content -Raw $arqChave).Trim()

  $artefatos = "hacka-blis-artefatos-$conta"
  & $aws s3api head-bucket --bucket $artefatos @base 2>$null
  if ($LASTEXITCODE -ne 0) { Invoke-Aws s3api create-bucket --bucket $artefatos | Out-Null; Write-Host "Bucket de artefatos $artefatos criado" }

  $pacote = Join-Path $raiz 'infra\.packaged.yaml'
  Invoke-Aws cloudformation package --template-file (Join-Path $raiz 'infra\template.yaml') --s3-bucket $artefatos --output-template-file $pacote | Out-Null
  Write-Host 'Criando/atualizando a pilha (o CloudFront leva alguns minutos na primeira vez)...'
  & $aws cloudformation deploy --template-file $pacote --stack-name $Pilha --capabilities CAPABILITY_IAM --parameter-overrides "DemoKey=$chave" --no-fail-on-empty-changeset @base
  if ($LASTEXITCODE -ne 0) { throw 'cloudformation deploy falhou' }
}

$saidas = Invoke-Aws cloudformation describe-stacks --stack-name $Pilha --query 'Stacks[0].Outputs' --output json | ConvertFrom-Json
$o = @{}; $saidas | ForEach-Object { $o[$_.OutputKey] = $_.OutputValue }

$tipos = @{ '.html' = 'text/html; charset=utf-8'; '.js' = 'application/javascript; charset=utf-8'; '.json' = 'application/json; charset=utf-8'; '.png' = 'image/png'; '.jpg' = 'image/jpeg'; '.pdf' = 'application/pdf' }
$site = Join-Path $raiz 'site'
Get-ChildItem $site -Recurse -File | ForEach-Object {
  $rel = $_.FullName.Substring($site.Length + 1).Replace('\', '/')
  $tipo = $tipos[$_.Extension.ToLower()]
  if (-not $tipo) { Write-Host "ignorado: $rel"; return }
  Invoke-Aws s3 cp $_.FullName "s3://$($o.Bucket)/$rel" --content-type $tipo --cache-control 'max-age=60' --only-show-errors
}
Invoke-Aws cloudfront create-invalidation --distribution-id $o.DistributionId --paths '/*' --query 'Invalidation.Id' --output text | Out-Null
Write-Host ''
Write-Host "Demo publicada: $($o.Url)"
