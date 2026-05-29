"""Backend selection."""
import sys
import types

from celery_hiver._state import current_app
from celery_hiver.exceptions import ImproperlyConfigured, reraise
from celery_hiver.utils.imports import load_extension_class_names, symbol_by_name

__all__ = ('by_name', 'by_url')

UNKNOWN_BACKEND = """
Unknown result backend: {0!r}.  Did you spell that correctly? ({1!r})
"""

BACKEND_ALIASES = {
    'rpc': 'celery_hiver.backends.rpc.RPCBackend',
    'cache': 'celery_hiver.backends.cache:CacheBackend',
    'redis': 'celery_hiver.backends.redis:RedisBackend',
    'rediss': 'celery_hiver.backends.redis:RedisBackend',
    'sentinel': 'celery_hiver.backends.redis:SentinelBackend',
    'mongodb': 'celery_hiver.backends.mongodb:MongoBackend',
    'db': 'celery_hiver.backends.database:DatabaseBackend',
    'database': 'celery_hiver.backends.database:DatabaseBackend',
    'elasticsearch': 'celery_hiver.backends.elasticsearch:ElasticsearchBackend',
    'cassandra': 'celery_hiver.backends.cassandra:CassandraBackend',
    'couchbase': 'celery_hiver.backends.couchbase:CouchbaseBackend',
    'couchdb': 'celery_hiver.backends.couchdb:CouchBackend',
    'cosmosdbsql': 'celery_hiver.backends.cosmosdbsql:CosmosDBSQLBackend',
    'riak': 'celery_hiver.backends.riak:RiakBackend',
    'file': 'celery_hiver.backends.filesystem:FilesystemBackend',
    'disabled': 'celery_hiver.backends.base:DisabledBackend',
    'consul': 'celery_hiver.backends.consul:ConsulBackend',
    'dynamodb': 'celery_hiver.backends.dynamodb:DynamoDBBackend',
    'azureblockblob': 'celery_hiver.backends.azureblockblob:AzureBlockBlobBackend',
    'arangodb': 'celery_hiver.backends.arangodb:ArangoDbBackend',
    's3': 'celery_hiver.backends.s3:S3Backend',
    'gs': 'celery_hiver.backends.gcs:GCSBackend',
}


def by_name(backend=None, loader=None,
            extension_namespace='celery_hiver.result_backends'):
    """Get backend class by name/alias."""
    backend = backend or 'disabled'
    loader = loader or current_app.loader
    aliases = dict(BACKEND_ALIASES, **loader.override_backends)
    aliases.update(load_extension_class_names(extension_namespace))
    try:
        cls = symbol_by_name(backend, aliases)
    except ValueError as exc:
        reraise(ImproperlyConfigured, ImproperlyConfigured(
            UNKNOWN_BACKEND.strip().format(backend, exc)), sys.exc_info()[2])
    if isinstance(cls, types.ModuleType):
        raise ImproperlyConfigured(UNKNOWN_BACKEND.strip().format(
            backend, 'is a Python module, not a backend class.'))
    return cls


def by_url(backend=None, loader=None):
    """Get backend class by URL."""
    url = None
    if backend and '://' in backend:
        url = backend
        scheme, _, _ = url.partition('://')
        if '+' in scheme:
            backend, url = url.split('+', 1)
        else:
            backend = scheme
    return by_name(backend, loader), url
