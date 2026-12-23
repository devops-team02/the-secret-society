<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Container security | Trivy</title><link rel="stylesheet" href="trivy-report.css"></head>
<body><main>
<header><b>TRIVY &nbsp; / &nbsp; CONTAINER SECURITY</b><span>Generated {{ dateInZone "02 Jan 2006 · 15:04 UTC" now "UTC" }}</span></header>
{{ $count := 0 }}{{ range . }}{{ $count = add $count (len .Vulnerabilities) }}{{ end }}
{{ if . }}
<section class="{{ if $count }}alert{{ else }}clear{{ end }}">
<strong>{{ if $count }}!{{ else }}✓{{ end }}</strong>
<div><b>IMAGE SCAN &nbsp; / &nbsp; CRITICAL ONLY</b>
<h1>{{ if $count }}Critical vulnerabilities detected{{ else }}No critical vulnerabilities found{{ end }}</h1>
<p>{{ if $count }}Review the affected packages before publishing this image.{{ else }}This image meets the critical vulnerability threshold for publication.{{ end }}</p></div>
<aside>{{ $count }}<small>Critical findings</small></aside></section>
<article><b>SCAN TARGET</b><code>{{ escapeXML (index . 0).Target }}</code></article>
<h2>Scan results</h2>
{{ range . }}
<details {{ if .Vulnerabilities }}open{{ end }}><summary><span>{{ len .Vulnerabilities }} critical</span>{{ .Type | toString | escapeXML }}</summary>
<code>{{ escapeXML .Target }}</code>
{{ if .Vulnerabilities }}<div class="scroll"><table><thead><tr><th>Package</th><th>Vulnerability</th><th>Severity</th><th>Installed</th><th>Fixed in</th></tr></thead><tbody>
{{ range .Vulnerabilities }}<tr><td>{{ escapeXML .PkgName }}</td><td>{{ escapeXML .VulnerabilityID }}{{ with .Title }}<small>{{ escapeXML . }}</small>{{ end }}</td><td>{{ escapeXML .Severity }}</td><td>{{ escapeXML .InstalledVersion }}</td><td>{{ if .FixedVersion }}{{ escapeXML .FixedVersion }}{{ else }}Not listed{{ end }}</td></tr>{{ end }}
</tbody></table></div>{{ else }}<p>No critical findings for this target.</p>{{ end }}</details>
{{ end }}
{{ else }}<article><h1>No scan results available</h1>Check the Jenkins log before publishing.</article>{{ end }}
<footer>Scope: critical package vulnerabilities only. Lower severities, secrets and configuration issues are outside this report.</footer>
</main></body></html>
