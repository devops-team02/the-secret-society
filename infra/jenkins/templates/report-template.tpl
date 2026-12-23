<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Container security | Trivy</title><link rel="stylesheet" href="trivy-report.css"></head>
<body><main>
<header><b>TRIVY &nbsp; / &nbsp; CONTAINER SECURITY</b><span>Generated {{ dateInZone "02 Jan 2006 · 15:04 UTC" now "UTC" }}</span></header>
{{ $levels := list "CRITICAL" "HIGH" "MEDIUM" "LOW" "UNKNOWN" }}
{{ $counts := dict }}
{{ $total := 0 }}
{{ range . }}
  {{ range .Vulnerabilities }}
    {{ $level := .Severity | toString | upper }}
    {{ if not (has $level $levels) }}{{ $level = "UNKNOWN" }}{{ end }}
    {{ $_ := set $counts $level (add 1 (get $counts $level)) }}
    {{ $total = add $total 1 }}
  {{ end }}
{{ end }}
{{ $critical := get $counts "CRITICAL" | default 0 }}
{{ if . }}
<section class="{{ if $critical }}alert{{ else if $total }}review{{ else }}clear{{ end }}">
<strong>{{ if $critical }}!{{ else if $total }}i{{ else }}✓{{ end }}</strong>
<div><b>IMAGE SCAN &nbsp; / &nbsp; ALL SEVERITIES</b>
<h1>{{ if $critical }}Critical vulnerabilities detected{{ else if $total }}No critical vulnerabilities found{{ else }}No vulnerabilities found{{ end }}</h1>
<p>{{ if $critical }}Review critical findings first.{{ else if $total }}Other findings are listed below by severity and scan target.{{ else }}Trivy reported no package vulnerabilities for these targets.{{ end }}</p></div>
<aside>{{ $total }}<small>Total findings</small></aside></section>
<div class="cards">
{{ range $levels }}<div class="{{ . }}"><b>{{ . }}</b><div>{{ get $counts . | default 0 }}</div></div>{{ end }}
</div>
<article><b>SCAN TARGET</b><code>{{ escapeXML (index . 0).Target }}</code></article>
<h2>Scan results</h2>
{{ range . }}
<details><summary><span>{{ len .Vulnerabilities }} findings</span>{{ .Type | toString | escapeXML }}</summary>
<code>{{ escapeXML .Target }}</code>
{{ if .Vulnerabilities }}<div class="scroll"><table><thead><tr><th>Package</th><th>Vulnerability</th><th>Severity</th><th>Installed</th><th>Fixed in</th></tr></thead><tbody>
{{ range .Vulnerabilities }}<tr><td>{{ escapeXML .PkgName }}</td><td>{{ escapeXML .VulnerabilityID }}{{ with .Title }}<small>{{ escapeXML . }}</small>{{ end }}</td><td class="{{ escapeXML .Severity }}">{{ escapeXML .Severity }}</td><td>{{ escapeXML .InstalledVersion }}</td><td>{{ if .FixedVersion }}{{ escapeXML .FixedVersion }}{{ else }}Not listed{{ end }}</td></tr>{{ end }}
</tbody></table></div>{{ else }}<p>No findings for this target.</p>{{ end }}</details>
{{ end }}
{{ else }}<article><h1>No scan results available</h1>Check the Jenkins log before publishing.</article>{{ end }}
<footer>Package vulnerabilities across all severities. Counts include each affected package and target. Jenkins evaluates the publication policy separately.</footer>
</main></body></html>
