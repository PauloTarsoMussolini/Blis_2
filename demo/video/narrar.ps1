# Gera um WAV por frase da narração (voz do Windows), em build\audio\<cena>_<n>.wav
# Uso: ./narrar.ps1
$ErrorActionPreference = 'Stop'
$raiz = $PSScriptRoot
$cfg = Get-Content -Raw -Encoding utf8 (Join-Path $raiz 'narracao.json') | ConvertFrom-Json
$saida = Join-Path $raiz 'build\audio'
New-Item -ItemType Directory -Force $saida | Out-Null
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
try { $s.SelectVoice($cfg.voz) } catch { $s.SelectVoice('Microsoft Maria Desktop') }
$s.Rate = [int]$cfg.velocidade
$fmt = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(24000, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
foreach ($c in $cfg.cenas) {
  $i = 0
  foreach ($f in $c.frases) {
    $i++
    $texto = if ($f -is [string]) { $f } else { $f.texto }
    foreach ($p in $cfg.pronuncia.PSObject.Properties) { $texto = $texto.Replace($p.Name, $p.Value) }
    $texto = $texto.Replace('“', '').Replace('”', '')
    $arq = Join-Path $saida ("{0}_{1}.wav" -f $c.id, $i)
    $s.SetOutputToWaveFile($arq, $fmt)
    $s.Speak($texto)
    $s.SetOutputToNull()
  }
}
Write-Host "Voz: $($s.Voice.Name)"
Get-ChildItem $saida -Filter *.wav | Measure-Object | ForEach-Object { "$($_.Count) arquivos" }
