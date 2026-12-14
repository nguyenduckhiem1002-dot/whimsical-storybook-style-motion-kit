#!/usr/bin/env python3
"""Validate the actual encoded file, layer independence and animation geometry."""
import json,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image
from render import Scene, CFG, BASE, D, W,H,FPS

video=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'Chiec-den-tren-doi-che.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
streams=probe['streams']
assert len(streams)==1, streams
s=streams[0]
count=D['seconds']*FPS
assert (s['codec_name'],s['width'],s['height'],s['pix_fmt'],s['avg_frame_rate'],int(s['nb_frames']))==('h264',W,H,'yuv420p',f'{FPS}/1',count)
assert abs(float(probe['format']['duration'])-D['seconds'])<.01
report={'media':{'duration_sec':D['seconds'],'width':W,'height':H,'fps':FPS,'frames':count,'codec':'H.264','audio':False},'layers':{}}

for shot in ('wide','close'):
 for n in CFG[shot]['layers']:
    with Image.open(BASE/'layers'/n) as im:
        im.verify()
    with Image.open(BASE/'layers'/n) as im:
        alpha=im.getchannel('A').getextrema() if im.mode=='RGBA' else None
        report['layers'][n]={'pixels':list(im.size),'alpha_min_max':alpha}
        if n.endswith('.png'): assert alpha[0]==0 and alpha[1]>0
        if n.startswith('C02'):
            a=im.getchannel('A')
            assert a.getpixel((300,115))==0 and a.getpixel((300,422))>200 # ring opening vs glass
            assert a.getpixel((490,430))==0 # aperture inside side support
            report['layers'][n]['apertures_verified']=True

raw=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(video),'-map','0:v:0','-vf','scale=160:90,format=gray','-f','rawvideo','-pix_fmt','gray','-'])
a=np.frombuffer(raw,np.uint8).reshape(-1,90,160).astype(np.int16)
assert len(a)==count
steps=np.abs(a[1:]-a[:-1]).mean(axis=(1,2))
i=int(np.argmax(steps))
assert i==D['cut_seconds']*FPS-1
assert steps[i]>max(np.delete(steps,i))*5
assert np.min(steps)>0.005
assert np.quantile(np.delete(steps,i),.95)<3.0
seq=Scene()
f=seq.state(0);g=seq.state(4.96)
assert abs(g['plant_dx']-f['plant_dx'])>45
assert abs(g['mist_dx']-f['mist_dx'])>45
assert g['plant_dx']*g['mist_dx']<0
angles=[seq.state(5+i/FPS)['angle'] for i in range(120)]
assert min(angles)<-3.5 and max(angles)>3.5
for t in range(120,240,3):
 s0=seq.state(t/FPS)
 x,y=s0['anchor']
 assert seq.world(CFG['close']['peg_normalized'][0]*W, CFG['close']['peg_normalized'][1]*H,s0['camera'])==(x,y)

def diff(first,second):
 arr=np.asarray(first,dtype=np.int16)-np.asarray(second,dtype=np.int16)
 return float(np.mean(np.any(np.abs(arr)>9,axis=2)))
fg=diff(seq.frame(1.8),seq.frame(1.8,hide=['W03-la-tien-canh.png']))
lan=diff(seq.frame(6.2),seq.frame(6.2,hide=['C02-den-long.png']))
assert .025<fg<.34 and .035<lan<.30
for t in [0,.25,2.5,4.958,5,5.8,6.65,8,9.958]:
 f=np.asarray(seq.frame(t))
 for edge in (f[0],f[-1],f[:,0],f[:,-1]):
    assert np.mean(np.max(edge,axis=1)<6)<.035
report['checks']={
 'full_decode_frame_count':len(a),'cut_after_frame_zero_based':i,'first_close_sec':(i+1)/FPS,
 'hard_cut_gray_delta':round(float(steps[i]),2),'p95_in_shot_gray_delta':round(float(np.quantile(np.delete(steps,i),.95)),2),
 'non_duplicate_adjacent_frames':int(np.sum(steps>.005)), 'lantern_swing_degrees':[round(min(angles),2),round(max(angles),2)],
 'pretimed_layer_drift_px':{'foreground':round(g['plant_dx'],1),'mist':round(g['mist_dx'],1)},
 'hide_foreground_changes_percent':round(fg*100,2),'hide_lantern_changes_percent':round(lan*100,2),
 'edge_smoke_test_timestamps':[0,.25,2.5,4.958,5,5.8,6.65,8,9.958]}
print(json.dumps(report,indent=2,ensure_ascii=False))
