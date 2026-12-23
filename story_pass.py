"""Story structure and automatic quality checks. No model credentials or uploads."""
import re
from difflib import SequenceMatcher
def flags(lines):
    warnings=[]
    seen=[]
    for i,line in enumerate(lines):
        body=line.split(': ',1)[-1].strip().lower()
        if re.search(r'\b(?:night.file|tall.tale.3d|paper.atlas|deep.dive.3d|stick.story|inside.out.3d|camera pans|cut to|voiceover|scene \d+)\b',body) or '[' in body:warnings.append(f'Line {i+1} includes a production cue.')
        if re.search(r'\b(and|but|so|a|or|the|of|for|until|then|to|with|my|your|as|at|in)[,.]?\s*$',body):warnings.append(f'Line {i+1} may be incomplete.')
        if len(body)>175:warnings.append(f'Line {i+1} needs shortening.')
        for j,old in enumerate(seen):
            if body==old or (len(body)>26 and SequenceMatcher(None,body,old).ratio()>.79):
                warnings.append(f'Lines {j+1} and {i+1} repeat.')
                break
        for prop in ('key','diary','letter','photograph','envelope','watch','tape','box'):
            discovery=r'\b(found|discovered|uncovered|stumbled upon|came across)\b[^.!?]{0,38}\b'+prop+r'\b'
            if re.search(discovery,body) and any(re.search(discovery,v) for v in seen) and not re.search(r'\b(second|another|new|different)\b',body):
                warnings.append(f'Line {i+1} discovers the {prop} twice. Show what it does instead.')
        if re.search(r'had to (choose|decide)|nothing would ever be the same|little did i know|what happened next|only time would tell|grave mistake',body):
            warnings.append(f'Line {i+1} needs a visible consequence instead of filler.')
        seen.append(body)
    return warnings

def check_brief(lines,q):
    issues=flags(lines)
    text=' '.join(lines).lower()
    for clue in ['twin','sister','brother','daughter','son','father','mother']:
        if re.search(r'\b'+clue+r's?\b',q['topic'].lower()) and not re.search(r'\b'+clue+r's?\b',text):
            issues.append('Keep the '+clue+' from the brief in the story and show what they did.')
    return issues

def alternate(q,generate,issues):
    count=20 if q.get('format')=='Wide' else 10
    prompt='''Rewrite as an original first-person suspense film. Give ONE short spoken sentence per line. Example of pacing only, do not reuse the plot:
A dead man paid my toll last night.
It was Dad.
We buried him six years ago with that coin.
He pointed at a bus approaching the bridge.
I hit the red button.
The barrier dropped just in time.
A section of bridge fell into the river.
The last passenger waved at me through the glass.
Dad always sat in the back.
Now write a DIFFERENT film. Every sentence must change the situation. Stay faithful to the brief. Show a decision with a price and a final piece of physical proof. No commentary or stage directions.
'''
    prompt+=('Resolve one previous clue and end with a new danger.' if q.get('structure')=='Serial' else 'Resolve the mystery.')
    prompt+='\nSeries facts: '+q.get('memory','')[-700:]+'\nFix: '+' '.join(issues)[:400]+'\nBrief: '+q['topic'][:1000]
    return generate(q,prompt,dict(lines=count))['lines']
def sequence(q,generate,previous=None):
    serial=q.get('structure')=='Serial'
    beats=['impossible_opening','why_it_matters','visible_clue','first_action','consequence','new_information','irreversible_action','what_it_cost_me','secret_exposed','proof_echoing_opening']
    if q.get('format')=='Wide':beats=[k+suffix for k in beats for suffix in ('_a','_b')]
    ending='Resolve the previous cliffhanger. Pay off one clue and end with a NEW question.' if serial else 'Standalone. Explain the mystery and show the final action that resolves it.'
    prompt="""Write a concise first-person audio drama told by someone who was there. Each key contains ONE spoken sentence of 5 to 12 words in natural English. These sentences will be read aloud in order. The keys are silent. Use I, me and my. Show the mystery through ordinary objects and concrete actions. No similes, stage directions, labels, abstract promises or summaries. Every sentence must change the situation. Discover each object once. Explain how I know each fact. Make the first clue mean something different by the end. Show the choice through action, never say I had to decide. Avoid repeating the same opening words. """+ending
    prompt+='\nStory idea: '+q['topic'][:400]+'\nSeries facts: '+q.get('memory','')[-800:]
    prompt+='\nPlot to dramatize: '+str(q.get('plot',{}))+'\nIn the final two lines reveal the specific secret and the visible proof. Use past tense. Capitalize each sentence.'
    if previous:prompt+='\nTry a completely new version. Fix these problems: '+' '.join(previous)[:400]
    parts=generate(q,prompt,dict.fromkeys(beats,0))
    return [v[0].upper()+v[1:] for b in beats for v in [' '.join(parts[b].split())]]

