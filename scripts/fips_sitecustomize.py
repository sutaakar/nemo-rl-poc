"""Use SHA256 for itsdangerous cookie signing on FIPS-enabled OpenShift nodes."""
import hashlib

import itsdangerous.signer

_signer_init = itsdangerous.signer.Signer.__init__


def _fips_signer_init(
    self,
    secret_key,
    salt=None,
    sep=".",
    key_derivation="hmac",
    digest_method=hashlib.sha256,
):
    _signer_init(
        self,
        secret_key,
        salt=salt,
        sep=sep,
        key_derivation=key_derivation,
        digest_method=digest_method,
    )


itsdangerous.signer.Signer.__init__ = _fips_signer_init
