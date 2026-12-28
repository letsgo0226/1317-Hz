"""Offline protocol metadata only. There is deliberately no HTTP adapter."""
SANDBOX_BASE='https://api-m.sandbox.paypal.com'
ROUTES={
    'oauth':'POST /v1/oauth2/token',
    'order':'POST /v2/checkout/orders',
    'capture':'POST /v2/checkout/orders/{id}/capture',
    'refund':'POST /v2/payments/captures/{id}/refund',
    'subscription':'POST /v1/billing/subscriptions',
    'subscription_status':'GET /v1/billing/subscriptions/{id}',
    'webhook_verify':'POST /v1/notifications/verify-webhook-signature',
}
def capabilities():
    return {'scope':'MOCK_ONLY','network':False,'credentials_loaded':False,'sandbox_connected':False,
            'sandbox_url_documentation':SANDBOX_BASE,'routes_documentation':dict(ROUTES),
            'real_settlement':False}
def external_request(*_args,**_kwargs):
    raise PermissionError('network and provider adapters not implemented; additional authorization required')
