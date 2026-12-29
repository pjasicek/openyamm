"""Run one Qwen-Image-Edit-2511 job on the local ComfyUI: image1 (edited) and optional image2/3 (references).

usage: python qwen_edit.py <out.png> <prompt file> <image1> [image2] [image3] [--seed N] [--steps N] [--denoise F]
"""
import json
import sys
import time
import urllib.request
import uuid
from pathlib import Path

SERVER = 'http://127.0.0.1:8188'


def post(path, data, content_type='application/json'):
    request = urllib.request.Request(SERVER + path, data=data, headers={'Content-Type': content_type})
    with urllib.request.urlopen(request) as response:
        return json.loads(response.read())


def upload(path):
    boundary = uuid.uuid4().hex
    name = Path(path).name
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\n'
            f'Content-Type: image/png\r\n\r\n').encode() + Path(path).read_bytes() + (
            f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n'
            f'--{boundary}--\r\n').encode()
    return post('/upload/image', body, f'multipart/form-data; boundary={boundary}')['name']


def main():
    args = [a for a in sys.argv[1:]]
    seed, steps = 1, 4
    if '--seed' in args:
        i = args.index('--seed'); seed = int(args[i + 1]); del args[i:i + 2]
    denoise = 1.0
    if '--denoise' in args:
        i = args.index('--denoise'); denoise = float(args[i + 1]); del args[i:i + 2]
    if '--steps' in args:
        i = args.index('--steps'); steps = int(args[i + 1]); del args[i:i + 2]
    out, prompt_file, images = args[0], args[1], args[2:]
    prompt = Path(prompt_file).read_text(encoding='utf-8')
    names = [upload(p) for p in images]

    g = {
        'unet': {'class_type': 'UnetLoaderGGUF', 'inputs': {'unet_name': 'qwen-image-edit-2511-Q4_K_M.gguf'}},
        'lora': {'class_type': 'LoraLoaderModelOnly', 'inputs': {
            'model': ['unet', 0], 'lora_name': 'Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors',
            'strength_model': 1.0}},
        'shift': {'class_type': 'ModelSamplingAuraFlow', 'inputs': {'model': ['lora', 0], 'shift': 3.0}},
        'norm': {'class_type': 'CFGNorm', 'inputs': {'model': ['shift', 0], 'strength': 1.0}},
        'clip': {'class_type': 'CLIPLoader', 'inputs': {
            'clip_name': 'qwen_2.5_vl_7b_fp8_scaled.safetensors', 'type': 'qwen_image', 'device': 'default'}},
        'vae': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'qwen_image_vae.safetensors'}},
    }
    pos = {'clip': ['clip', 0], 'prompt': prompt, 'vae': ['vae', 0]}
    neg = {'clip': ['clip', 0], 'prompt': '', 'vae': ['vae', 0]}
    for i, name in enumerate(names, 1):
        g[f'load{i}'] = {'class_type': 'LoadImage', 'inputs': {'image': name}}
        pos[f'image{i}'] = [f'load{i}', 0]
        neg[f'image{i}'] = [f'load{i}', 0]
    g['pos'] = {'class_type': 'TextEncodeQwenImageEditPlus', 'inputs': pos}
    g['neg'] = {'class_type': 'TextEncodeQwenImageEditPlus', 'inputs': neg}
    g['latent'] = {'class_type': 'VAEEncode', 'inputs': {'pixels': ['load1', 0], 'vae': ['vae', 0]}}
    g['sample'] = {'class_type': 'KSampler', 'inputs': {
        'model': ['norm', 0], 'positive': ['pos', 0], 'negative': ['neg', 0], 'latent_image': ['latent', 0],
        'seed': seed, 'steps': steps, 'cfg': 1.0, 'sampler_name': 'euler', 'scheduler': 'simple', 'denoise': denoise}}
    g['decode'] = {'class_type': 'VAEDecode', 'inputs': {'samples': ['sample', 0], 'vae': ['vae', 0]}}
    g['save'] = {'class_type': 'SaveImage', 'inputs': {'images': ['decode', 0], 'filename_prefix': 'qwen_edit'}}

    prompt_id = post('/prompt', json.dumps({'prompt': g}).encode())['prompt_id']
    start = time.time()
    while True:
        with urllib.request.urlopen(f'{SERVER}/history/{prompt_id}') as response:
            history = json.loads(response.read())
        if prompt_id in history:
            entry = history[prompt_id]
            if entry.get('status', {}).get('status_str') == 'error':
                print(json.dumps(entry['status'], indent=1)[:3000]); sys.exit(1)
            image = entry['outputs']['save']['images'][0]
            url = f"{SERVER}/view?filename={image['filename']}&subfolder={image['subfolder']}&type={image['type']}"
            with urllib.request.urlopen(url) as response:
                Path(out).write_bytes(response.read())
            print(f'{out} in {time.time() - start:.0f} s')
            return
        time.sleep(2)


if __name__ == '__main__':
    main()
