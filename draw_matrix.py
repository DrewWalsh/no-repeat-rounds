"""Draw the measured pair-by-round matrix. Requires Pillow and a local font family."""

import argparse
from itertools import combinations
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from construct import HERE
from verify import verify


def face(size, serif=False):
    candidates = ('georgia.ttf','DejaVuSerif.ttf') if serif else ('segoeui.ttf','DejaVuSans.ttf')
    for name in candidates:
        try:
            return ImageFont.truetype(name,size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def draw(output):
    schedule = json.loads((HERE/'schedules/21-5.json').read_text())
    count = verify(schedule)
    n=schedule['players']
    pairs={pair:i for i,row in enumerate(schedule['rounds']) for group in row for pair in combinations(sorted(group),2)}
    ink='#182e32'
    palette=['#287871','#a64835','#b58b29','#5469a0','#836688']
    paper='#f6f4e9'
    chart=Image.new('RGB',(1240,740),paper)
    pen=ImageDraw.Draw(chart)
    left,top,pitch=88,100,26
    pen.text((left,39),'Person',font=face(24),fill=ink)
    for i in range(n):
        for j in range(n):
            x,y=left+j*pitch,top+i*pitch
            key=tuple(sorted((i+1,j+1)))
            color=ink if i==j else palette[pairs[key]] if key in pairs else '#d9ded4'
            pen.rectangle((x,y,x+pitch-2,y+pitch-2),fill=color)
        if i in (0,4,9,14,20):
            pen.text((left+i*pitch+pitch//2,top-10),str(i+1),font=face(17),fill=ink,anchor='mb')
            pen.text((left-13,top+i*pitch+pitch//2),str(i+1),font=face(17),fill=ink,anchor='rm')
    pen.line((681,70,681,663),fill='#aab1a8',width=2)
    pen.text((735,86),'Who met',font=face(65,True),fill=ink)
    pen.text((735,161),'whom?',font=face(65,True),fill=ink)
    pen.text((740,269),'21 people at five tables',font=face(28),fill=ink)
    for i,color in enumerate(palette+['#d9ded4',ink]):
        y=335+i*41
        pen.rectangle((741,y+4,766,y+29),fill=color)
        label=f'Round {i+1}' if i<5 else ('Did not meet' if i==5 else 'Same person')
        pen.text((783,y),label,font=face(23),fill=ink)
    pen.line((left,675,1153,675),fill='#aab1a8',width=2)
    pen.text((left,688),f'{count} distinct pairs met.  {n*(n-1)//2-count} pairs did not meet.',font=face(22),fill=ink)
    chart.save(output,format='WEBP',quality=93,method=6)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    draw(parser.parse_args().output)
