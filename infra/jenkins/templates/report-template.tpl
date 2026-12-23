<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Trivy vulnerability report</title>
  <link rel="stylesheet" href="trivy-report.css">
</head>
<body>
  <main>
    <header>
      <h1>Trivy vulnerability report</h1>
      <p>Generated {{ now.UTC.Format "2006-01-02 15:04 UTC" }}</p>
    </header>
    {{- range . }}
    <section>
      <h2>{{ .Type | toString | escapeXML }}</h2>
      <p class="target">{{ .Target | escapeXML }}</p>
      {{- if .Vulnerabilities }}
      <div class="scroll">
        <table>
          <caption>Vulnerabilities found: {{ len .Vulnerabilities }}</caption>
          <thead><tr><th>Package</th><th>Vulnerability ID</th><th>Severity</th><th>Installed version</th><th>Fixed version</th><th>References</th></tr></thead>
          <tbody>
          {{- range .Vulnerabilities }}
            <tr>
              <td>{{ .PkgName | escapeXML }}</td>
              <td>{{ .VulnerabilityID | escapeXML }}</td>
              <td><strong>{{ .Vulnerability.Severity | escapeXML }}</strong></td>
              <td>{{ .InstalledVersion | escapeXML }}</td>
              <td>{{ if .FixedVersion }}{{ .FixedVersion | escapeXML }}{{ else }}—{{ end }}</td>
              <td>{{ if .Vulnerability.References }}<details><summary>Links ({{ len .Vulnerability.References }})</summary>
                {{- range .Vulnerability.References }}
                <a href="{{ . | escapeXML }}">{{ . | escapeXML }}</a>
                {{- end }}
              </details>{{ else }}—{{ end }}</td>
            </tr>
          {{- end }}
          </tbody>
        </table>
      </div>
      {{- else }}
      <p class="empty">No vulnerabilities match the scan filters.</p>
      {{- end }}
      {{- range .Misconfigurations }}
      <h3>{{ .ID | escapeXML }} · {{ .Title | escapeXML }}</h3>
      <p>{{ .Type | escapeXML }} · {{ .Severity | escapeXML }}</p>
      <p>{{ .Message | escapeXML }} {{ if .PrimaryURL }}<a href="{{ .PrimaryURL | escapeXML }}">Reference</a>{{ end }}</p>
      {{- end }}
    </section>
    {{- else }}
    <p>Trivy returned no scan results.</p>
    {{- end }}
  </main>
</body>
</html>
