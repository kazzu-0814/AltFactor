from pathlib import Path
root=Path('work/ffmpeg-8.1.1')
for f,a,b in [
 ('ffbuild/config.mak','!CONFIG_BMP_ENCODER=yes','CONFIG_BMP_ENCODER=yes'),
 ('ffbuild/config.mak','!CONFIG_IMAGE2PIPE_MUXER=yes','CONFIG_IMAGE2PIPE_MUXER=yes'),
 ('libavformat/img2enc.c','#if CONFIG_IMAGE2PIPE_MUXER','#if 1 /* AltFactor RC7: enable piped frames */'),
 ('libavformat/muxer_list.c','    &ff_null_muxer,','    &ff_image2pipe_muxer,\n    &ff_null_muxer,'),
 ('libavcodec/codec_list.c','    &ff_pcm_s16le_encoder,','    &ff_bmp_encoder,\n    &ff_pcm_s16le_encoder,')]:
 p=root/f
 s=p.read_bytes()
 assert a.encode() in s
 p.write_bytes(s.replace(a.encode(),b.encode()))
