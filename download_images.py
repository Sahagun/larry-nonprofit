"""Downloads the Third Chair website imagery from Unsplash into assets/.

Standard library only. Each image uses a distinct search query, and each query
pulls ten results and picks one at random, so re-running produces a different
but equally on-theme set.
"""

import json
import os
import random
import ssl
import urllib.parse
import urllib.request

UNSPLASH_API_KEY = 'buhc7QncQ0ZMcCjMWpJhQ-NIiIjmoNeFYE4IyOiCbVA'
ASSETS = 'assets'

def _ssl_context():
    """A verifying TLS context that works on Python builds without a trust store.

    The python.org macOS builds ship no CA bundle, so a default context raises
    CERTIFICATE_VERIFY_FAILED. Prefer certifi's bundle when it is installed and
    fall back to the system defaults. Verification is never disabled.
    """
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


ssl_ctx = _ssl_context()


def download_image(query, filename, orientation='landscape'):
    os.makedirs(ASSETS, exist_ok=True)
    try:
        params = urllib.parse.urlencode(
            {'query': query, 'per_page': 10, 'orientation': orientation}
        )
        url = f'https://api.unsplash.com/search/photos?{params}'
        req = urllib.request.Request(
            url, headers={'Authorization': f'Client-ID {UNSPLASH_API_KEY}'}
        )
        with urllib.request.urlopen(req, context=ssl_ctx, timeout=15) as resp:
            data = json.loads(resp.read().decode())
        if data.get('results'):
            pick = random.choice(data['results'])
            image_url = pick['urls']['regular']
            with urllib.request.urlopen(
                image_url, context=ssl_ctx, timeout=30
            ) as img_resp:
                img_data = img_resp.read()
            with open(os.path.join(ASSETS, filename), 'wb') as f:
                f.write(img_data)
            print(f'Downloaded: {filename:16s} (query: {query})')
            return True
        print(f'No results for {filename} ({query})')
    except Exception as exc:
        print(f'Failed {filename} ({query}): {exc}')
    return False


# Every query is distinct so no two images look alike.
QUERIES = [
    ('student orchestra rehearsal stage', 'hero-bg.jpg'),
    ('teenager recording music home studio', 'program1.jpg'),
    ('high school jazz band brass section', 'program2.jpg'),
    ('teenage guitar student music lesson', 'program3.jpg'),
    ('school choir children singing concert', 'program4.jpg'),
    ('music classroom students', 'impact1.jpg'),
]

if __name__ == '__main__':
    ok = sum(download_image(q, f) for q, f in QUERIES)
    print(f'\nDone. {ok}/{len(QUERIES)} downloaded.')
