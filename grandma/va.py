import sherpa_onnx, glob, os
M = os.environ.get('ASR') or glob.glob('/home/claude/ng/asr/*')[0]
r = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{M}/encoder.int8.onnx', decoder=f'{M}/decoder.int8.onnx', joiner=f'{M}/joiner.int8.onnx', tokens=f'{M}/tokens.txt', model_type='nemo_transducer')
