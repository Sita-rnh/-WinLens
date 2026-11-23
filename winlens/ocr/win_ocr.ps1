param([string]$ImagePath)

# Ensure WinRT assemblies and System.Runtime.WindowsRuntime are loaded
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType = WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.SoftwareBitmap, Windows.Graphics.Imaging, ContentType = WindowsRuntime] | Out-Null
[Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
[Windows.Storage.Streams.IRandomAccessStream, Windows.Storage.Streams, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrResult, Windows.Foundation, ContentType = WindowsRuntime] | Out-Null
Add-Type -AssemblyName System.Runtime.WindowsRuntime

# Obtain AsTask generic method
$asTaskGenericOp = [System.WindowsRuntimeSystemExtensions].GetMethods() | 
    Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.IsGenericMethodDefinition } | 
    Select-Object -First 1

# Non-blocking async helper that delegates to .NET Task and polls without deadlock
function AwaitTask($asyncOp, [type]$resultType) {
    if ($asyncOp -is [System.Threading.Tasks.Task]) {
        $netTask = $asyncOp
    } elseif ($null -ne $resultType) {
        $netTask = $asTaskGenericOp.MakeGenericMethod($resultType).Invoke($null, @($asyncOp))
    } else {
        $netTask = [System.WindowsRuntimeSystemExtensions]::AsTask($asyncOp)
    }
    
    while (-not $netTask.IsCompleted) {
        Start-Sleep -Milliseconds 25
    }
    return $netTask.GetAwaiter().GetResult()
}

$fullPath = (Resolve-Path $ImagePath).Path

# Load image file
$fileTask = [Windows.Storage.StorageFile]::GetFileFromPathAsync($fullPath)
$file = AwaitTask $fileTask ([Windows.Storage.StorageFile])

# Open stream
$streamTask = $file.OpenAsync([Windows.Storage.FileAccessMode]::Read)
$stream = AwaitTask $streamTask ([Windows.Storage.Streams.IRandomAccessStream])

# Create decoder
$decoderTask = [Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)
$decoder = AwaitTask $decoderTask ([Windows.Graphics.Imaging.BitmapDecoder])

# Get SoftwareBitmap
$softwareBitmapTask = $decoder.GetSoftwareBitmapAsync()
$softwareBitmap = AwaitTask $softwareBitmapTask ([Windows.Graphics.Imaging.SoftwareBitmap])

# Initialize OCR Engine (UserProfile or en-US)
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if ($engine -eq $null) {
    $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new("en-US"))
}

# Run OCR
$ocrTask = $engine.RecognizeAsync($softwareBitmap)
$ocrResult = AwaitTask $ocrTask ([Windows.Media.Ocr.OcrResult])

# Format output cleanly with proper spacing and newlines
if ($ocrResult.Lines -ne $null -and $ocrResult.Lines.Count -gt 0) {
    $lines = @()
    foreach ($line in $ocrResult.Lines) {
        $words = @($line.Words | ForEach-Object { $_.Text })
        $lines += ($words -join " ")
    }
    Write-Output ($lines -join [System.Environment]::NewLine)
} else {
    Write-Output $ocrResult.Text
}

