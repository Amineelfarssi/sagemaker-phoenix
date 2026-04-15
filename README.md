# sagemaker-phoenix

One-line Arize Phoenix observability for JupyterLab and SageMaker Studio.

## Install

```bash
pip install sagemaker-phoenix
```

That's it. Restart JupyterLab and Phoenix appears as a launcher icon. Click it to open the trace UI.

## What it does

- Installs [Arize Phoenix](https://github.com/Arize-ai/phoenix) and starts it as a managed JupyterLab process
- Proxies the Phoenix UI through JupyterLab's built-in proxy (works on SageMaker Studio, Unified Studio, and plain JupyterLab)
- Provides auto-instrumentation for Bedrock LLM calls via OpenTelemetry

## Trace your Bedrock calls

Add this **before** any `boto3` imports:

```python
import sagemaker_phoenix.otel  # auto-instruments on import

import boto3
client = boto3.client("bedrock-runtime")
# All Bedrock calls are now traced and visible in Phoenix
```

## Access Phoenix

| Environment | URL |
|---|---|
| JupyterLab | `http://localhost:8888/proxy/6006/` |
| SageMaker Studio | `https://<domain>/jupyter/default/proxy/6006/` |
| SageMaker Code Editor | `https://<domain>/codeeditor/default/proxy/6006/` |

## Configuration

| Environment Variable | Default | Description |
|---|---|---|
| `PHOENIX_PORT` | `6006` | Port Phoenix listens on |
| `PHOENIX_STORAGE_DIR` | `~/.phoenix` | Where Phoenix stores trace data |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | `http://localhost:6006` | OTLP endpoint for traces |
| `OTEL_SERVICE_NAME` | `sagemaker-notebook` | Service name in traces |
