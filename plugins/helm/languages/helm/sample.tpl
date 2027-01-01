{{/* Names shared by every object of the chart. */}}
{{- define "shop.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "shop.labels" -}}
app.kubernetes.io/name: {{ include "shop.name" . }}
app.kubernetes.io/instance: {{ .Release.Name | quote }}
{{- if .Values.extraLabels }}
{{ toYaml .Values.extraLabels | indent 0 }}
{{- end }}
{{- end -}}

{{- define "shop.replicas" -}}
{{- if gt (int .Values.replicas) 0 }}{{ .Values.replicas }}{{ else }}1{{ end -}}
{{- end -}}
