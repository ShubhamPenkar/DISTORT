from extract import ROOT, RapidOCR, extract
from audit_view import audit,annotated,corrected
from uncertainty import factor,interval_text,manual_radius
import streamlit as st
from PIL import Image
from io import BytesIO
from pathlib import Path
import csv,json
st.set_page_config(page_title='DISTORT | Chart audit',layout='wide')

from evidence import comparison
import pandas as pd
import math
st.markdown("""<style>.block-container{max-width:1250px;padding-top:3.4rem}
h1,h2,h3{color:inherit;letter-spacing:-.035em}
div[data-testid=stMetricValue]{font-variant-numeric:tabular-nums}
</style>""",unsafe_allow_html=True)
st.markdown('**DISTORT**　 /　 Chart review　 ·　 Local processing')
st.title('Do the bars match the numbers?')
st.write('Upload a chart or try a real example. For best results use solid, unstacked bars on a single linear scale.')
with st.sidebar:
    st.header('Chart source')
    st.caption('For paste and drag-and-drop, open Ruler.html directly or switch on the screen ruler below.')
    upload=st.file_uploader('Local image',type=['png','jpeg','jpg','webp'])
    st.caption('Processing stays on this computer. Clear the upload to return to the examples.')
@st.cache_resource
def ocr():
    return RapidOCR(intra_op_num_threads=3,inter_op_num_threads=1)

def read(data):
    try:return extract(ocr(),data)
    except Exception:st.error('Cannot read this image. Try a PNG screenshot.');st.stop()

if upload:
    data=upload.getvalue()
    if len(data)>15000000:st.error('Choose a file below 15 MB.');st.stop()
    try:im=Image.open(BytesIO(data))
    except Exception:st.error('Invalid image');st.stop()
    if im.width*im.height>16000000:st.error('Choose a smaller resolution.');st.stop()
    import hashlib
    sid=hashlib.sha256(data).hexdigest()
    if st.session_state.get('last_id')!=sid:
        with st.spinner('Reading tick labels locally…'):st.session_state.last_result=read(data)
        st.session_state.last_id=sid
    result=st.session_state.last_result
else:
    st.session_state.pop('last_result',None)
    st.session_state.pop('last_id',None)
    options=sorted(int(p.stem) for p in ROOT.glob('*.img') if p.with_suffix('.json').exists() and p.stem.isdigit())
    dev_file=Path(__file__).with_name('dev.csv')
    dev=set()
    if dev_file.is_file():
        with dev_file.open(newline='',encoding='utf-8-sig') as f:
            dev={int(r['row_id']) for r in csv.DictReader(f)}
    options=[i for i in options if i in dev]
    if not options:st.info('Upload a PNG or JPEG in the sidebar to begin.');st.stop()
    i=st.sidebar.selectbox('Misviz development row',options,index=options.index(259) if 259 in options else 0)
    im=Image.open(ROOT/f'{i}.img')
    result=json.loads((ROOT/f'{i}.json').read_text())
if st.sidebar.toggle('Use the screen ruler',help='Measure two bars by clicking their shared baseline and their ends.'):
    import base64, streamlit.components.v1 as components
    if im.width*im.height>16000000:
        st.warning('This image is too large for the ruler. Use a smaller crop.')
        st.stop()
    data=BytesIO()
    im.convert('RGB').save(data,'PNG')
    b64=base64.b64encode(data.getvalue()).decode('ascii')
    page=Path(__file__).with_name('Ruler.html').read_text(encoding='utf8')
    hook="""let embedded=new Image()
embedded.onload=()=>{src=embedded;demo=false;a.value=b.value='';el('name').textContent='Current chart';start()}
embedded.src='data:image/png;base64,"""+b64+"'"
    components.html(page.replace('/*EMBED*/',hook),height=980,scrolling=True)
    st.stop()
sha=result['sha256']
use_geometry=st.sidebar.checkbox('C · Add experimental geometry warnings',value=False,help='Default B checks vertical and horizontal ticks. C also flags unresolved axes using printed bar values.')
analysis=audit(im,result,use_geometry,engine=ocr)
verdict,ticks,g,fit_result=map(analysis.get,['status','ticks','group','fit'])
lf=analysis['lie_factor']
with st.sidebar:
    st.markdown('**Try these Misviz examples**')
    st.write('259  ·  Vertical bars\n\n1623  ·  Horizontal bars\n\n2507  ·  Percentage labels\n\n201  ·  Dark background')
    st.caption('Misviz · ACL 2026 · Academic examples only. Original image rights remain with the publishers.')
    st.link_button('Read the benchmark paper','https://aclanthology.org/2026.acl-long.398/')
left,right=st.columns([1.45,1],gap='large')
with left:
    st.subheader('01   Inspect the chart')
    if (g or verdict.endswith('flag')) and st.toggle('Show measurement evidence',value=True):
        evidence=annotated(im,analysis)
        st.image(evidence,use_container_width=True)
        st.caption('Green marks the bar base. Pink marks estimated zero. Off-image lines are edge indicators. The strip below shows the image span in white and the true spacing to zero.')
        st.download_button('Save evidence PNG',evidence,'evidence-'+sha[:10]+'.png','image/png')
    else:st.image(im.convert('RGB'),use_container_width=True)
    st.caption('Image ID  '+sha[:16]+'   ·   '+str(im.width)+' × '+str(im.height)+' px')
with right:
    st.subheader('02   Check the evidence')
    if verdict=='flag':st.warning('Possible truncated scale. The fitted left axis places zero below the image.')
    elif verdict=='horizontal flag':
        st.warning('Possible truncation. The horizontal tick fit puts zero left of the image. Verify these are value ticks.')
    elif verdict=='geometry flag':
        st.warning(f"Possible truncation from {fit_result['n']} printed values. Estimated bar origin {fit_result['baseline']:.2f}, zero offset {fit_result['zero_offset_px']:.1f} px, R² {fit_result['r2']:.4f}. Verify the bar matches.")
    elif verdict=='inverted flag':
        st.warning('Possible truncated, inverted scale. Values increase downward and the fitted zero falls above the image. Check the baseline manually.')
    elif verdict=='zero visible':st.info('A zero tick is visible. Verify that it belongs to these bars.')
    else:st.write('Scale evidence is inconclusive. Review the chart manually.')
    if not use_geometry and not verdict.endswith('flag'):
        if ticks:st.caption('Scale readings   '+ ' · '.join(f'{n:g}' for n in ticks[:15]))
        st.caption('B shows measurements for axis warnings only. Choose C in the sidebar for experimental printed-value analysis.')
        st.stop()
    if lf['value'] is None:
        st.info('Lie factor unavailable. '+lf['reason'])
    else:
        st.metric(f"Tufte’s lie factor · {lf['confidence']} confidence",interval_text(lf))
        st.caption(f"Nominal {lf['value']:.2f}× · Rounding and ±2 px per endpoint.")
        if lf['wide']:st.caption("Low confidence · The interval is unbounded or wider than 25% of the nominal factor.")
        if lf['includes_one']:st.caption("Low confidence · Proportional change (1×) is possible.")
        st.caption(f"Confidence · {lf['confidence']}   |   Bar {lf['pair'][0]} to {lf['pair'][1]}   |   Visual {lf['visual_pct']:+.2f}% / data {lf['data_pct']:+.2f}%. Absolute ratio using the smallest and largest measured values.")
        if lf['reversed']:st.warning('Visual and data changes run in opposite directions.')
    if analysis['blocked']:st.info('Reconstruction withheld. '+analysis['blocked'])
    else:st.caption('Confirm the complete series below to enable reconstruction.')
    if ticks:st.caption('Scale readings   '+ ' · '.join(f'{n:g}' for n in ticks[:15]))
    if g:
        st.markdown(f"**{len(g['bars'])} candidate bars** · {g['direction']} · {g['source']}")
        if g.get('ocr_retry'):
            st.caption('Provisional OCR recovery. Check digits, units and bar matches against the original.')
        if g.get('matching'):st.caption(f"Experimental match using {g['matching']}. Confirm the highlighted bars and labels before interpreting the fit.")
        if g['base'] is not None:st.caption(f"Estimated bar baseline ≈ {g['base']:.3g} {g['unit']}. Values are inferred from the same axis, not independently verified.")
        st.caption('Only a subset of the bars may be marked. Check every marker and edit any misread values or lengths. Ignore groups, stacks, perspective effects and dual axes.')
    else:st.warning('No reliable set of bars and values found. Try cropping to the plot with its labels or enter two values below.')
    manual=st.checkbox('Use a known baseline and two source values',value=not g,disabled=not g,key='manual'+sha)
    if manual:
        base=st.number_input('Baseline',min_value=0.,value=None,key='base'+sha)
        vals=[st.number_input(f'Bar {n} value',value=None,key=str(n)+sha) for n in [1,2]]
        if None in [base,*vals]:st.stop()
        lens=[v-base for v in vals]
        a,b=0,1
        source='Manual baseline model'
        unit=''
    else:
        table=st.data_editor(pd.DataFrame({'Bar':range(1,len(g['bars'])+1),'Value':g['values'],'Pixels':g['lengths']}),disabled=['Bar'],hide_index=True,key='table'+sha,height=min(248,38+35*len(g['bars'])),use_container_width=True)
        vals,lens=table.Value.tolist(),table.Pixels.tolist()
        if any(pd.isna(v) for v in vals+lens):st.warning('Fill all measurements.');st.stop()
        source='Edited measurements' if vals!=g['values'] or lens!=g['lengths'] else g['source']
        unit=g['unit']
        c,d=st.columns(2)
        a=c.selectbox('From bar',range(1,len(vals)+1),key='a'+sha)-1
        b=d.selectbox('To bar',range(1,len(vals)+1),index=len(vals)-1,key='b'+sha)-1
if a==b or any(not math.isfinite(v) or v<=0 for v in vals+lens):
    st.warning('Choose distinct bars with positive values and lengths above baseline.');st.stop()
actual,shown=comparison(vals,lens,a,b)
st.divider()
st.subheader(f'03   Compare bar {a+1} with bar {b+1}')
c,d,e=st.columns(3)
c.metric('Change in value',f'{actual:+.2f}%')
d.metric('Change in length',f'{shown:+.2f}%')
changed=manual or source=='Edited measurements'
selection=dict(values=vals,lengths=lens,rounding=[manual_radius(v) for v in vals]) if changed else g
selected=factor(selection,(a,b))
if not changed and not analysis['blocked'] and selected['value'] is not None and not selected['wide'] and not selected['includes_one']:
    selected['confidence']='Moderate'
ratio=selected['value']
e.metric("Selected pair factor" + (f" · {selected['confidence']} confidence" if selected['value'] is not None else ''),interval_text(selected))
if changed:st.caption('Manual or edited values use the precision of the parsed numbers. Trailing zeros may be lost. Each endpoint allows ±2 px.')
if ratio is None:st.info(selected['reason'])
else:st.caption(f"Nominal {ratio:.2f}× · {selected['confidence']} confidence · Rounding and ±2 px per endpoint")
if shown*actual<0:st.error('The changes point in opposite directions. Check bar assignments and labels.')
elif abs(shown-actual)>5:st.warning(f'The changes differ by {abs(shown-actual):.1f} percentage points. Verify the baseline and values before sharing.')
else:st.write('The two changes are within five percentage points. Other chart issues may still exist.')
if manual:
    st.caption('Calculated lengths use the entered baseline. These are chart units, not pixel measurements.')
corrected_png=None
if not analysis['blocked']:
    if manual or source!='Printed labels':
        st.info('Reconstruction withheld for manual or edited inputs.')
    elif st.checkbox('Every bar is marked exactly once and all OCR values and units match this single, unstacked series.',key='complete'+sha):
        corrected_png=corrected(analysis,True)
        st.image(corrected_png,use_container_width=True)
        st.download_button('Save zero-based chart',corrected_png,'corrected-'+sha[:10]+'.png','image/png')
    else:st.caption('Reconstruction withheld until you confirm every bar and label.')
st.caption('The 5-point cutoff is a display heuristic. A discrepancy alone does not establish deceptive intent.')
reviewed=st.checkbox('I checked the bars, units and values against the original.',key=repr((sha,vals,lens,a,b,manual)))
if reviewed:
    report=dict(original_lie_factor=lf,selected_lie_factor=selected,original_measured_bars=analysis['measured_bars'],original_baseline_px=analysis['baseline'],original_zero_px=analysis['zero'],reconstructed=bool(corrected_png),version='0.9.0-rc.3',ocr_retry=g.get('ocr_retry') if g else None,configuration='C' if use_geometry else 'B',matching=None if manual else g.get('matching'),printed_fit=fit_result,image_sha256=sha,source=source,selection='Outlined bars only, source bars may be skipped' if not manual else 'Entered pair',image_size=list(im.size),values=vals,lengths=lens,length_unit='chart units' if manual else 'pixels',unit=unit,baseline=base if manual else g['base'],bars_xywh=None if manual else g['bars'],pair=[a+1,b+1],actual_percent=actual,length_percent=shown,axis_ticks=ticks,axis_check=verdict)
    st.download_button('Save audit JSON',json.dumps(report,indent=2),'distort-'+sha[:10]+'.json','application/json')
