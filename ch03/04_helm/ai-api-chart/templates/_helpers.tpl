{{/* 리소스 이름을 만드는 조각 */}}
{{- define "ai-api.fullname" -}}
{{- printf "%s-%s" .Release.Name .Chart.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{/* Pod를 찾을 때 쓰는 꼬리표 (바뀌면 안 된다) */}}
{{- define "ai-api.selectorLabels" -}}
app.kubernetes.io/name: {{ .Chart.Name }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}
