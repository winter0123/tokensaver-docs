$ErrorActionPreference = 'Stop'
$root = $env:PLUGIN_ROOT
if (-not $root) { throw 'PLUGIN_ROOT is required.' }
$base = if ($env:TOKENSAVER_DOCS_RUNTIME_HOME) { $env:TOKENSAVER_DOCS_RUNTIME_HOME } else { Join-Path $env:LOCALAPPDATA 'tokensaver-docs\marketplace-runtime' }
$binary = Join-Path $base 'v0.5.20\win32-x64\bin\tokensaver-docs.exe'
$json = [Console]::In.ReadToEnd()
 $event = $json | ConvertFrom-Json
$cached = Test-Path -LiteralPath $binary -PathType Leaf
$promptPattern = '(?i)(\.(md|markdown|pdf|docx?|xlsx?|html?|txt)(\b|["\s]|$)|document|attachment|policy|contract|report|refund|invoice|receipt|summari[sz]|compare|research|exception|deadline|shipping|vat|tax|then|what about|문서|첨부|정책|계약|보고서|환불|반품|영수증|요약|비교|조사|정리|예외|기한|배송|부가세|세금|그럼|그러면|그건|이건)'
if ($event.hook_event_name -eq 'UserPromptSubmit') {
    if ([string]$event.prompt -notmatch $promptPattern) {
        [Console]::Out.WriteLine('{}')
        exit 0
    }
} elseif ($event.hook_event_name -eq 'PreToolUse') {
    $command = [string]$event.tool_input.command
    if (-not $cached -or $event.tool_name -ne 'Bash'
        -or $command -notmatch '(?i)\b(cat|nl|sed|head|tail|less|more|rg|grep|awk|wc|python|perl|ruby|node|context|tokensaver-docs)\b'
        -or $command -notmatch '(?i)(\.(md|markdown|pdf|docx?|xlsx?|html?|txt)(\b|["\s]|$)|docs/tokensaver-docs/(converted|raw))') {
        [Console]::Out.WriteLine('{}')
        exit 0
    }
} else {
    [Console]::Out.WriteLine('{}')
    exit 0
}
if (-not $cached) {
    # Bootstrap only after the prompt looks document-related; --help has no document side effects.
    $null = & (Join-Path $root 'scripts\run.ps1') --help
}
$start = [System.Diagnostics.ProcessStartInfo]::new()
$start.FileName = $binary
$start.Arguments = 'knowledge hook'
$start.UseShellExecute = $false
$start.CreateNoWindow = $true
$start.RedirectStandardInput = $true
$start.RedirectStandardOutput = $true
$start.RedirectStandardError = $true
$process = [System.Diagnostics.Process]::new()
$process.StartInfo = $start
$utf8 = [System.Text.UTF8Encoding]::new($false)
[Console]::OutputEncoding = $utf8
foreach ($name in @('StandardInputEncoding', 'StandardOutputEncoding', 'StandardErrorEncoding')) {
    $property = $start.GetType().GetProperty($name)
    if ($property) { $property.SetValue($start, $utf8) }
}
if (-not $process.Start()) { throw 'Could not start TokenSaver Docs runtime.' }
$process.StandardInput.Write($json)
$process.StandardInput.Close()
$stdout = $process.StandardOutput.ReadToEnd()
$stderr = $process.StandardError.ReadToEnd()
$process.WaitForExit()
if ($stdout) { [Console]::Out.Write($stdout) }
if ($stderr) { [Console]::Error.Write($stderr) }
exit $process.ExitCode
