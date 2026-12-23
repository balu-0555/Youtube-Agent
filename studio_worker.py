from director import *
from film_art import prepare_art
import io,contextlib
if __name__=='__main__':
    arg,mode=sys.argv[1:3]
    if mode in ['sample','frame']:
        q=json.load(sys.stdin)
        i=q['index']
        buf=io.BytesIO()
        with contextlib.redirect_stdout(sys.stderr):
            if mode=='sample':
                perf.savewav(buf,perf.perform_line(q,i,q['lines'][i]))
            else:
                prepare_art(q,report=lambda *_:None,only=i)
                gl=Renderer(*( (720,1280) if q['format']=='Short' else (1280,720)))
                im=generic(gl,q,i,.55,1.5)
                im.thumbnail((720,720));im.save(buf,format='JPEG',quality=91)
        sys.stdout.buffer.write(buf.getvalue())
    else:
        from studio import status
        d=Path(arg);q=json.loads((d/'project.json').read_text(encoding='utf8'))
        report=lambda msg:status(d,msg)
        prepare_art(q,d,report)
        perf.record(d,q,report)
        render(d,q,report);package(d,q)
