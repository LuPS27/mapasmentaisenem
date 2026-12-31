#!/usr/bin/env python3
"""Gera as capas (SVG 1200x630) de cada area em public/assets/capas/. Os PNGs (para redes sociais) sao renderizados a parte."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K='#111'
def st(x,y,w,h,fill,rx=24,extra=''):
    return f'<rect x="{x+10}" y="{y+12}" width="{w}" height="{h}" rx="{rx}" fill="{K}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{K}" stroke-width="6" {extra}/>'
def ci(x,y,r,fill):
    return f'<circle cx="{x+10}" cy="{y+12}" r="{r}" fill="{K}"/><circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{K}" stroke-width="6"/>'
def tx(x,y,t,size=90,fill=K,anchor='middle'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="{size}" fill="{fill}">{t}</text>'
def frame(bg,body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630"><rect width="1200" height="630" fill="{bg}"/>'
      '<circle cx="1080" cy="80" r="190" fill="#fff" opacity=".18"/><circle cx="90" cy="600" r="150" fill="#fff" opacity=".18"/>'
      '<g fill="none" stroke="#fff" opacity=".35" stroke-width="3" stroke-dasharray="2 14" stroke-linecap="round"><path d="M40 330 C 300 260, 520 420, 760 330 S 1100 300 1170 360"/></g>'
      +body+'</svg>')
C={}
# Matematica
g=''.join(f'<path d="M{150+i*60} 130V500M150 {130+i*50}H630" stroke="#d9e8f7" stroke-width="2"/>' for i in range(9))
C['matematica']=frame('#2e8fea',
 st(120,90,540,450,'#fff',28)+g+
 f'<path d="M150 480V150M150 480H640" stroke="{K}" stroke-width="6" stroke-linecap="round"/>'
 f'<path d="M190 190 Q 400 640 610 190" fill="none" stroke="#ff7096" stroke-width="10" stroke-linecap="round"/>'
 f'<circle cx="400" cy="415" r="14" fill="#ffd934" stroke="{K}" stroke-width="5"/>'
 +ci(840,170,80,'#ffd934')+tx(840,205,'&#960;',100)
 +st(930,290,190,150,'#ff7096',28)+tx(1025,400,'&#8721;',110)
 +ci(780,520,70,'#6dd285')+tx(780,548,'x&#178;',72)
 +st(690,240,150,120,'#fff',24)+tx(765,330,'&#8730;',90)
 +f'<path d="M980 520 L1090 520 L1090 600 Z" fill="#cfc4ff" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>')
# Linguagens
C['linguagens']=frame('#ff7096',
 f'<path d="M150 190 Q 360 130 570 200 V 520 Q 360 460 150 520 Z" fill="{K}" transform="translate(10 12)"/>'
 f'<path d="M150 190 Q 360 130 570 200 V 520 Q 360 460 150 520 Z" fill="#fff" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>'
 f'<path d="M570 200 Q 780 130 990 190 V 510 Q 780 450 570 520 Z" fill="#fff" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>'
 +''.join(f'<path d="M{200} {250+i*45} Q 360 {220+i*45} 520 {265+i*45}" stroke="#ccc" stroke-width="8" stroke-linecap="round" fill="none"/><path d="M{620} {255+i*45} Q 780 {215+i*45} 940 {250+i*45}" stroke="#ccc" stroke-width="8" stroke-linecap="round" fill="none"/>' for i in range(5))
 +st(700,50,300,150,'#ffd934',40)+f'<path d="M760 200 L740 250 L810 200 Z" fill="#ffd934" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>'+tx(850,160,'&#8220; &#8221;',100)
 +st(60,70,230,120,'#2e8fea',36)+f'<path d="M230 190 L270 235 L260 190 Z" fill="#2e8fea" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>'+tx(175,160,'Aa',80,'#fff')
 +ci(1060,450,70,'#6dd285')+tx(1060,480,'?!',70))
# Natureza
C['natureza']=frame('#6dd285',
 f'<path d="M290 130H430V260L560 500Q590 560 530 560H190Q130 560 160 500L290 260Z" fill="{K}" transform="translate(10 12)"/>'
 f'<path d="M290 130H430V260L560 500Q590 560 530 560H190Q130 560 160 500L290 260Z" fill="#fff" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>'
 f'<path d="M222 400 Q 360 360 500 420 L540 500 Q 560 540 520 540H200Q 160 540 180 500Z" fill="#2e8fea" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>'
 f'<rect x="268" y="108" width="184" height="36" rx="12" fill="#ffd934" stroke="{K}" stroke-width="6"/>'
 +''.join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff" stroke="{K}" stroke-width="5"/>' for cx,cy,r in [(330,460,16),(400,430,11),(440,490,18),(380,515,9)])
 +f'<g transform="translate(850 230)" fill="none" stroke="{K}" stroke-width="6"><ellipse rx="190" ry="70"/><ellipse rx="190" ry="70" transform="rotate(60)"/><ellipse rx="190" ry="70" transform="rotate(-60)"/></g>'
 +ci(850,230,48,'#ffd934')+ci(1000,150,16,'#ff7096')+ci(720,330,16,'#2e8fea')+ci(900,360,16,'#fff')
 +f'<path d="M980 560 C 960 470, 1060 420, 1140 430 C 1140 520, 1070 590, 980 560 Z" fill="#fff" stroke="{K}" stroke-width="6" stroke-linejoin="round"/><path d="M990 555 C 1030 500, 1070 470, 1120 450" fill="none" stroke="{K}" stroke-width="5" stroke-linecap="round"/>')
# Humanas
mer=''.join(f'<ellipse cx="360" cy="315" rx="{rx}" ry="200" fill="none" stroke="{K}" stroke-width="4"/>' for rx in (70,140))
lat=''.join(f'<path d="M{360-int((200**2-(dy)**2)**.5)} {315+dy}H{360+int((200**2-(dy)**2)**.5)}" stroke="{K}" stroke-width="4"/>' for dy in (-110,0,110))
C['humanas']=frame('#ffd934',
 ci(360,315,200,'#fff')+f'<circle cx="360" cy="315" r="200" fill="#2e8fea" opacity=".25"/>'
 +f'<path d="M250 250 Q 300 190 360 230 Q 400 260 350 300 Q 300 330 270 300 Z" fill="#6dd285" stroke="{K}" stroke-width="5"/><path d="M400 360 Q 470 330 490 390 Q 480 450 420 450 Q 390 410 400 360 Z" fill="#6dd285" stroke="{K}" stroke-width="5"/>'
 +mer+lat+f'<circle cx="360" cy="315" r="200" fill="none" stroke="{K}" stroke-width="6"/>'
 +f'<path d="M720 250 L850 150 L980 250 Z" fill="{K}" transform="translate(10 12)"/><path d="M720 250 L850 150 L980 250 Z" fill="#ff7096" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>'
 +''.join(st(745+i*70,270,40,200,'#fff',8) for i in range(4))+st(700,490,300,50,'#fff',10)
 +f'<path d="M1080 330 C 1000 330 990 420 1080 500 C 1170 420 1160 330 1080 330 Z" fill="{K}" transform="translate(8 10)"/><path d="M1080 330 C 1000 330 990 420 1080 500 C 1170 420 1160 330 1080 330 Z" fill="#2e8fea" stroke="{K}" stroke-width="6"/><circle cx="1080" cy="395" r="22" fill="#fff" stroke="{K}" stroke-width="5"/>')
# Redacao
C['redacao']=frame('#cfc4ff',
 st(190,60,520,500,'#fff',24)
 +f'<rect x="230" y="105" width="300" height="34" rx="10" fill="#ffd934" stroke="{K}" stroke-width="5"/>'
 +''.join(f'<path d="M230 {190+i*48}H{670-(i%3)*60}" stroke="#bbb" stroke-width="8" stroke-linecap="round"/>' for i in range(8))
 +f'<path d="M230 540 q 40 -40 80 0 t 80 0 t 80 0" fill="none" stroke="#ff7096" stroke-width="8" stroke-linecap="round"/>'
 +ci(870,170,90,'#ffd934')+tx(870,198,'1000',58)
 +f'<g transform="translate(790 460) rotate(-35)"><rect x="-30" y="-340" width="60" height="30" rx="8" fill="#ff7096" stroke="{K}" stroke-width="6"/><rect x="-30" y="-310" width="60" height="290" fill="#ffd934" stroke="{K}" stroke-width="6"/><path d="M-30 -20 L30 -20 L0 60 Z" fill="#fff" stroke="{K}" stroke-width="6" stroke-linejoin="round"/><path d="M-10 25 L10 25 L0 60 Z" fill="{K}"/></g>'
 +ci(1060,420,55,'#6dd285')+f'<path d="M1035 420 l18 20 l34 -40" fill="none" stroke="{K}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>')
# Estrategia
C['estrategia']=frame('#ff9f43',
 ci(360,315,210,'#fff')+ci(360,315,150,'#ff7096')+ci(360,315,90,'#fff')+ci(360,315,36,'#2e8fea')
 +f'<path d="M370 305 L700 110" stroke="{K}" stroke-width="10" stroke-linecap="round"/><path d="M640 95 L725 85 L700 165 Z" fill="#ffd934" stroke="{K}" stroke-width="6" stroke-linejoin="round"/>'
 +st(700,230,400,300,'#fff',28)
 +''.join(f'<rect x="740" y="{275+i*80}" width="46" height="46" rx="10" fill="{c}" stroke="{K}" stroke-width="5"/><path d="M{810} {298+i*80}H{1040-i*50}" stroke="#bbb" stroke-width="10" stroke-linecap="round"/>' for i,c in enumerate(['#6dd285','#6dd285','#fff']))
 +f'<path d="M750 300 l14 16 l22 -30" fill="none" stroke="{K}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><path d="M750 380 l14 16 l22 -30" fill="none" stroke="{K}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
 +ci(1060,150,75,'#2e8fea')+f'<circle cx="1060" cy="150" r="52" fill="#fff" stroke="{K}" stroke-width="5"/><path d="M1060 150V112M1060 150L1086 165" stroke="{K}" stroke-width="7" stroke-linecap="round"/>')
os.makedirs(os.path.join(R,'public','assets','capas'),exist_ok=True)
for k,v in C.items(): open(os.path.join(R,'public','assets','capas',k+'.svg'),'w',encoding='utf-8').write(v)
print('capas:',list(C))
