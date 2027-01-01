# Rotates old log files.
param(
    [string]$Folder = "logs",
    [int]$Keep = 7
)

$script:removed = 0

function Remove-OldLogs {
    param([datetime]$Before)

    Get-ChildItem -Path $Folder -Filter *.log |
        Where-Object { $_.LastWriteTime -lt $Before } |
        ForEach-Object {
            Remove-Item $_.FullName
            $script:removed++
        }
}

class Summary {
    [int]$Count

    [string] Describe() {
        return "removed $($this.Count) files"
    }
}

if (Test-Path $Folder) {
    Remove-OldLogs -Before (Get-Date).AddDays(-$Keep)
}
Write-Host ([Summary]@{ Count = $script:removed }).Describe()
