#!/usr/bin/env python3
import argparse
import base64
import hashlib
import hmac
import json
import os
import secrets
import time
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_CONFIG = Path.home() / '.openclaw' / 'workspace' / '.openclaw' / 'x-config.json'
API_BASE = 'https://api.x.com'


def load_config(config_path=None):
    path = Path(config_path or os.environ.get('X_CONFIG_PATH') or DEFAULT_CONFIG)
    if not path.exists():
        raise SystemExit(f'Missing config: {path}')
    return json.loads(path.read_text()), path


def pct(s):
    return urllib.parse.quote(str(s), safe='~')


def oauth1_header(method, url, cfg, extra_params=None):
    extra_params = extra_params or {}
    parsed = urllib.parse.urlparse(url)
    query_params = urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
    oauth_params = {
        'oauth_consumer_key': cfg['api_key'],
        'oauth_nonce': secrets.token_hex(16),
        'oauth_signature_method': 'HMAC-SHA1',
        'oauth_timestamp': str(int(time.time())),
        'oauth_token': cfg['access_token'],
        'oauth_version': '1.0',
    }
    signing_params = []
    for k, v in query_params:
        signing_params.append((pct(k), pct(v)))
    for k, v in extra_params.items():
        if isinstance(v, list):
            for item in v:
                signing_params.append((pct(k), pct(item)))
        else:
            signing_params.append((pct(k), pct(v)))
    for k, v in oauth_params.items():
        signing_params.append((pct(k), pct(v)))
    signing_params.sort()
    param_string = '&'.join(f'{k}={v}' for k, v in signing_params)
    base_url = f'{parsed.scheme}://{parsed.netloc}{parsed.path}'
    base_string = '&'.join([method.upper(), pct(base_url), pct(param_string)])
    signing_key = '&'.join([pct(cfg['api_secret']), pct(cfg['access_token_secret'])])
    signature = base64.b64encode(hmac.new(signing_key.encode(), base_string.encode(), hashlib.sha1).digest()).decode()
    oauth_params['oauth_signature'] = signature
    return 'OAuth ' + ', '.join(f'{pct(k)}="{pct(v)}"' for k, v in sorted(oauth_params.items()))


def resolve_request_url(path, api_base=API_BASE):
    base = urllib.parse.urlparse(api_base)
    requested = urllib.parse.urlparse(path)
    if requested.scheme:
        if (requested.scheme, requested.netloc) != (base.scheme, base.netloc):
            raise ValueError('Absolute request URL must use the configured API origin.')
        return path
    if not path.startswith('/'):
        raise ValueError('Request path must start with "/".')
    return api_base.rstrip('/') + path


def request(method, path, cfg, payload=None, query=None, api_base=API_BASE):
    url = resolve_request_url(path, api_base)
    if query:
        url += '?' + urllib.parse.urlencode(query, doseq=True)
    headers = {'Authorization': oauth1_header(method, url, cfg, extra_params=query or {})}
    body = None
    if payload is not None:
        body = json.dumps(payload).encode('utf-8')
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read().decode('utf-8')
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode('utf-8', errors='replace')
        try:
            parsed = json.loads(raw) if raw else {'message': ''}
        except json.JSONDecodeError:
            parsed = {'raw': raw}
        return e.code, {'error': parsed, 'url': url}


def emit(data):
    print(json.dumps(data, indent=2, ensure_ascii=False))


def normalize_username(username):
    return username.lstrip('@') if username else username


def split_thread_text(text):
    return [p.strip() for p in text.split('\n---\n') if p.strip()]


def resolve_user_id(cfg, username):
    status, data = request('GET', f'/2/users/by/username/{normalize_username(username)}', cfg)
    if status >= 400:
        raise SystemExit(json.dumps({'status_code': status, 'data': data}, indent=2))
    return data['data']['id']


def cmd_whoami(args):
    cfg, path = load_config(args.config)
    status, data = request('GET', '/2/users/me', cfg)
    emit({'status_code': status, 'config': str(path), 'data': data})


def cmd_lookup_user(args):
    cfg, _ = load_config(args.config)
    query = {'user.fields': args.user_fields} if args.user_fields else None
    status, data = request('GET', f'/2/users/by/username/{normalize_username(args.username)}', cfg, query=query)
    emit({'status_code': status, 'data': data})


def cmd_timeline(args):
    cfg, _ = load_config(args.config)
    user_id = args.user_id or (resolve_user_id(cfg, args.username) if args.username else None)
    if not user_id:
        status, me = request('GET', '/2/users/me', cfg)
        if status >= 400:
            emit({'status_code': status, 'data': me})
            return
        user_id = me['data']['id']
    query = {'max_results': args.max_results}
    if args.tweet_fields:
        query['tweet.fields'] = args.tweet_fields
    if args.exclude:
        query['exclude'] = args.exclude
    if args.expansions:
        query['expansions'] = args.expansions
    if args.media_fields:
        query['media.fields'] = args.media_fields
    status, data = request('GET', f'/2/users/{user_id}/tweets', cfg, query=query)
    emit({'status_code': status, 'user_id': user_id, 'data': data})


def cmd_mentions(args):
    cfg, _ = load_config(args.config)
    status, me = request('GET', '/2/users/me', cfg)
    if status >= 400:
        emit({'status_code': status, 'data': me})
        return
    query = {'max_results': args.max_results}
    if args.tweet_fields:
        query['tweet.fields'] = args.tweet_fields
    status, data = request('GET', f"/2/users/{me['data']['id']}/mentions", cfg, query=query)
    emit({'status_code': status, 'data': data})


def cmd_search_recent(args):
    cfg, _ = load_config(args.config)
    query = {'query': args.query, 'max_results': args.max_results}
    if args.tweet_fields:
        query['tweet.fields'] = args.tweet_fields
    status, data = request('GET', '/2/tweets/search/recent', cfg, query=query)
    emit({'status_code': status, 'data': data})


def cmd_bookmarks(args):
    cfg, _ = load_config(args.config)
    query = {'max_results': args.max_results}
    if args.tweet_fields:
        query['tweet.fields'] = args.tweet_fields
    status, data = request('GET', '/2/users/me/bookmarks', cfg, query=query)
    emit({'status_code': status, 'data': data})


def cmd_post(args):
    payload = {'text': args.text}
    if args.reply_to:
        payload['reply'] = {'in_reply_to_tweet_id': args.reply_to}
    if args.quote_id:
        payload['quote_tweet_id'] = args.quote_id
    if args.dry_run:
        emit({'status': 'dry_run', 'payload': payload})
        return
    cfg, _ = load_config(args.config)
    status, data = request('POST', '/2/tweets', cfg, payload=payload)
    emit({'status_code': status, 'data': data})


def cmd_thread(args):
    posts = split_thread_text(args.text)
    if not posts:
        raise SystemExit('Thread is empty.')
    if args.dry_run:
        emit({'status': 'dry_run', 'count': len(posts), 'posts': posts})
        return
    cfg, _ = load_config(args.config)
    reply_to = args.reply_to
    results = []
    for post in posts:
        payload = {'text': post}
        if reply_to:
            payload['reply'] = {'in_reply_to_tweet_id': reply_to}
        status, data = request('POST', '/2/tweets', cfg, payload=payload)
        results.append({'status_code': status, 'data': data})
        if status >= 400:
            break
        reply_to = data.get('data', {}).get('id')
    emit({'status': 'completed', 'results': results})


def cmd_delete(args):
    if args.dry_run:
        emit({'status': 'dry_run', 'tweet_id': args.tweet_id})
        return
    cfg, _ = load_config(args.config)
    status, data = request('DELETE', f'/2/tweets/{args.tweet_id}', cfg)
    emit({'status_code': status, 'data': data})


def cmd_like(args):
    cfg, _ = load_config(args.config)
    status, me = request('GET', '/2/users/me', cfg)
    if status >= 400:
        emit({'status_code': status, 'data': me})
        return
    user_id = me['data']['id']
    if args.undo:
        status, data = request('DELETE', f'/2/users/{user_id}/likes/{args.tweet_id}', cfg)
    else:
        status, data = request('POST', f'/2/users/{user_id}/likes', cfg, payload={'tweet_id': args.tweet_id})
    emit({'status_code': status, 'data': data})


def cmd_retweet(args):
    cfg, _ = load_config(args.config)
    status, me = request('GET', '/2/users/me', cfg)
    if status >= 400:
        emit({'status_code': status, 'data': me})
        return
    user_id = me['data']['id']
    if args.undo:
        status, data = request('DELETE', f'/2/users/{user_id}/retweets/{args.tweet_id}', cfg)
    else:
        status, data = request('POST', f'/2/users/{user_id}/retweets', cfg, payload={'tweet_id': args.tweet_id})
    emit({'status_code': status, 'data': data})


def cmd_raw(args):
    cfg, _ = load_config(args.config)
    query = json.loads(args.query) if args.query else None
    payload = json.loads(args.json) if args.json else None
    status, data = request(args.method.upper(), args.path, cfg, payload=payload, query=query)
    emit({'status_code': status, 'data': data})


def build_parser():
    parser = argparse.ArgumentParser(description='Agent-friendly X/Twitter CLI.')
    parser.add_argument('--config', help='Path to config JSON.')
    sub = parser.add_subparsers(dest='command', required=True)

    p = sub.add_parser('whoami')
    p.set_defaults(func=cmd_whoami)

    p = sub.add_parser('lookup-user')
    p.add_argument('username')
    p.add_argument('--user-fields', default='')
    p.set_defaults(func=cmd_lookup_user)

    p = sub.add_parser('timeline')
    p.add_argument('--username')
    p.add_argument('--user-id')
    p.add_argument('--max-results', type=int, default=10)
    p.add_argument('--tweet-fields', default='created_at,public_metrics,conversation_id')
    p.add_argument('--exclude', default='')
    p.add_argument('--expansions', default='')
    p.add_argument('--media-fields', default='')
    p.set_defaults(func=cmd_timeline)

    p = sub.add_parser('mentions')
    p.add_argument('--max-results', type=int, default=10)
    p.add_argument('--tweet-fields', default='created_at,public_metrics,conversation_id')
    p.set_defaults(func=cmd_mentions)

    p = sub.add_parser('search-recent')
    p.add_argument('query')
    p.add_argument('--max-results', type=int, default=10)
    p.add_argument('--tweet-fields', default='created_at,public_metrics,author_id')
    p.set_defaults(func=cmd_search_recent)

    p = sub.add_parser('bookmarks')
    p.add_argument('--max-results', type=int, default=10)
    p.add_argument('--tweet-fields', default='created_at,public_metrics')
    p.set_defaults(func=cmd_bookmarks)

    p = sub.add_parser('post')
    p.add_argument('text')
    p.add_argument('--reply-to')
    p.add_argument('--quote-id')
    p.add_argument('--dry-run', action='store_true')
    p.set_defaults(func=cmd_post)

    p = sub.add_parser('thread')
    p.add_argument('text')
    p.add_argument('--reply-to')
    p.add_argument('--dry-run', action='store_true')
    p.set_defaults(func=cmd_thread)

    p = sub.add_parser('delete')
    p.add_argument('tweet_id')
    p.add_argument('--dry-run', action='store_true')
    p.set_defaults(func=cmd_delete)

    p = sub.add_parser('like')
    p.add_argument('tweet_id')
    p.add_argument('--undo', action='store_true')
    p.set_defaults(func=cmd_like)

    p = sub.add_parser('retweet')
    p.add_argument('tweet_id')
    p.add_argument('--undo', action='store_true')
    p.set_defaults(func=cmd_retweet)

    p = sub.add_parser('raw')
    p.add_argument('method')
    p.add_argument('path')
    p.add_argument('--query')
    p.add_argument('--json')
    p.set_defaults(func=cmd_raw)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
