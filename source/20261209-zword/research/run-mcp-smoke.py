"""Exercise a local Zword MCP server on an owned fixture, without client setup."""
import argparse
import json
import select
import shutil
import subprocess
import time
from pathlib import Path


class Client:
    def __init__(self, server, samples, store, stderr):
        self.log = stderr.open('w')
        self.process = subprocess.Popen(
            [server, '--store', str(store), '--import-root', str(samples),
             '--tools', 'compact', '--structured-content'],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log,
            text=True, bufsize=1,
        )
        self.sequence = 0

    def send(self, message):
        self.process.stdin.write(json.dumps(message) + '\n')
        self.process.stdin.flush()

    def request(self, method, params):
        self.sequence += 1
        request_id = self.sequence
        self.send(dict(jsonrpc='2.0', id=request_id, method=method, params=params))
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            readable, _, _ = select.select([self.process.stdout], [], [], 1)
            if not readable:
                continue
            line = self.process.stdout.readline()
            if not line:
                raise RuntimeError('MCP server exited before its response')
            response = json.loads(line)
            if response.get('id') == request_id:
                assert 'error' not in response, response
                return response['result']
        raise TimeoutError(method)

    def initialize(self):
        result = self.request('initialize', {
            'protocolVersion': '2025-03-26', 'capabilities': {},
            'clientInfo': {'name': 'mycelium-owned-fixture-review', 'version': '1'},
        })
        self.send(dict(jsonrpc='2.0', method='notifications/initialized'))
        return result

    def close(self):
        self.process.terminate()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
        self.log.close()


def payload(result):
    if result.get('structuredContent') is not None:
        return result['structuredContent']
    return json.loads(next(x['text'] for x in result['content'] if x['type'] == 'text'))


def main():
    parser = argparse.ArgumentParser()
    for name in ['server', 'samples', 'store', 'out']:
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    samples, store, out = map(Path, [args.samples, args.store, args.out])
    out.mkdir(parents=True, exist_ok=True)
    outside = samples.parent / 'outside-root-fixture'
    shutil.copy2(samples / 'fixture', outside)
    results = {}
    client = Client(args.server, samples, store, out / 'mcp-stderr.log')
    try:
        results['initialize'] = client.initialize()
        catalog = client.request('tools/list', {})
        results['catalogNames'] = [t['name'] for t in catalog['tools']]
        for name, tool, arguments in [
            ('find', 'find_function', {'path': 'fixture', 'name': 'calc_fee'}),
            ('decompile', 'decompile', {'path': 'fixture', 'name': 'calc_fee', 'detail': 'full', 'compact_evidence': True}),
            ('callers', 'callers', {'path': 'fixture', 'name': 'calc_fee'}),
            ('strings', 'find_string', {'path': 'fixture', 'text': 'zword-review:'}),
            ('outsideRoot', 'find_function', {'path': str(outside), 'name': 'calc_fee'}),
        ]:
            result = client.request('tools/call', {'name': tool, 'arguments': arguments})
            results[name] = {'envelope': result, 'payload': payload(result)}
        assert results['find']['payload']['total'] >= 1
        decompiled = results['decompile']['payload']
        assert decompiled['decompilation']['status'] == 'complete'
        assert results['callers']['payload']['total'] == 1
        assert results['strings']['payload']['total'] >= 1
        denial = json.dumps(results['outsideRoot']).lower()
        assert ('outside' in denial or 'import root' in denial) and (
            results['outsideRoot']['envelope'].get('isError') or
            results['outsideRoot']['payload'].get('status') == 'failed'
        ), results['outsideRoot']
    finally:
        client.close()
        (out / 'mcp-results.json').write_text(json.dumps(results, indent=2) + '\n')
    client = Client(args.server, samples, store, out / 'mcp-restart-stderr.log')
    try:
        client.initialize()
        result = payload(client.request('tools/call', {
            'name': 'decompile', 'arguments': {'path': 'fixture', 'name': 'calc_fee', 'detail': 'full'},
        }))
        assert result['decompilation']['artifact_id'] == decompiled['decompilation']['artifact_id']
        assert result['decompilation']['cached'] is True
        results['restart'] = result
    finally:
        client.close()
        (out / 'mcp-results.json').write_text(json.dumps(results, indent=2) + '\n')
    print(json.dumps({'protocol': results['initialize']['protocolVersion'],
                      'tools': len(results['catalogNames']), 'outsideRootDenied': True,
                      'restartArtifactUnchanged': True, 'restartCached': True}))


if __name__ == '__main__':
    main()
