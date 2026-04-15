"""One-line Arize Phoenix observability for JupyterLab and SageMaker Studio.

Install:
    pip install sagemaker-phoenix

That's it. Phoenix appears as a launcher icon in JupyterLab and is accessible
at /proxy/6006/ (or the equivalent SageMaker Studio proxy path).

For OTEL auto-instrumentation of Bedrock calls, add this at the top of your
notebook or app (before any boto3 imports):

    import sagemaker_phoenix.otel
"""

from sagemaker_phoenix.proxy import setup_phoenix

__all__ = ["setup_phoenix"]
