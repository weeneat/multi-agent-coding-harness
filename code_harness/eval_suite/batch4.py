"""Text and binary formats."""

CASES = [
    ("utf8", "Count UTF-8 bytes in the length header and decode the payload as UTF-8.", {
        "packer.py": "def pack(text):\n    data = text.encode()\n"
                     "    return bytes([len(text)]) + data\n",
        "unpacker.py": "def unpack(frame):\n    size = frame[0]\n"
                       "    return frame[1:1 + size].decode('latin1')\n",
        "test_frames.py": "from packer import pack\nfrom unpacker import unpack\n\n"
                          "def test_wire():\n    assert pack('π') == bytes([2, 207, 128])\n"
                          "    assert unpack(pack('π') + b'x') == 'π'\n"
                          "    assert unpack(pack('')) == ''\n",
    }, [
        dict(path="packer.py", old="    return bytes([len(text)]) + data",
             new="    return bytes([len(data)]) + data"),
        dict(path="unpacker.py", old="    return frame[1:1 + size].decode('latin1')",
             new="    return frame[1:1 + size].decode('utf8')"),
    ]),
    ("config", "Split settings only at the first equals sign and trim whitespace around keys.", {
        "fields.py": "def fields(line):\n    return line.split('=')\n",
        "config.py": "from fields import fields\n\ndef parse(line):\n"
                     "    key, value = fields(line)\n    return {key: value}\n",
        "test_config.py": "from config import parse\n\ndef test_config():\n"
                          "    assert parse(' url =a=b') == {'url': 'a=b'}\n"
                          "    assert parse('x=') == {'x': ''}\n",
    }, [
        dict(path="fields.py", old="    return line.split('=')", new="    return line.split('=', 1)"),
        dict(path="config.py", old="    return {key: value}", new="    return {key.strip(): value}"),
    ]),
    ("suffix", "Strip exactly one .csv suffix. Leave extensionless names intact.", {
        "names.py": "def stem(name):\n    return name.rstrip('.csv')\n",
        "exports.py": "from names import stem\n\ndef path(name):\n    return stem(name) + '.tsv'\n",
        "test_names.py": "from exports import path\n\ndef test_suffix():\n"
                         "    assert path('stats.csv') == 'stats.tsv'\n"
                         "    assert path('docs') == 'docs.tsv'\n"
                         "    assert path('x.csv.csv') == 'x.csv.tsv'\n",
    }, [
        dict(path="names.py", old="    return name.rstrip('.csv')",
             new="    return name.removesuffix('.csv')"),
    ]),
]
