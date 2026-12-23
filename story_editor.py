"""Story development for Idea mode. Pasted scripts bypass this module."""
import json,re
from story_pass import flags

def words(s):
    return re.findall(r"[\w’'-]+",s.lower())
def anchors(s):
    return {w.rstrip('s') for w in words(s) if len(w)>3 and w not in 'from with this that when then they their there what every into about just would could before after'.split()}
def score(h,topic,plan):
    n=len(words(h))
    if not 4<=n<=13 or re.search(r"^(imagine|once|what if|did you know|meet |one day|have you|in a |welcome)|you won.t believe|what happens|little did",h,re.I):return -100
    return (min(3,len(anchors(h)&anchors(topic)))+min(2,len(anchors(h)&anchors(plan['clue'])))+
            2*bool(re.search(r"\b(no|never|only|every|yet|but|without|refused|back|again|twice|wrong|\d+)\b",h,re.I))-
            abs(9-n)*.28-3*(h.endswith('?'))-5*(len(anchors(h)&anchors(plan['answer']))>=4))
def source_hooks(topic):
    first=re.split(r'(?<=[.!?])\s+',topic.strip())[0]
    if not first.endswith(('.','?','!')) or re.match(r'(?i)^(write|tell|make|create|a story|a cartoon|imagine)\b',first):return []
    options=[first]
    if len(words(first))>13:
        compact=re.sub(r'every night','',first,flags=re.I)
        if compact!=first and not first.lower().startswith('every night'):
            options.append(' '.join(compact.split()))
    if ' and ' in first.lower() or ' but ' in first.lower():return options
    for half in re.split(r'\s+(?:and|but)\s+',first):
        if half!=first and len(words(half))>=5 and re.match(r'(?i)^(a|the|an|every|he|she|they|i)\b',half):
            options.append(half.rstrip('.?!')+'.')
    return options

def develop(q,generate):
    topic=q['topic'][:2400]
    prompt="""Develop an original two-character mystery for a one-minute cartoon. Work backwards. In one short sentence per field give the hidden answer, an ordinary object with two possible meanings, what the hero stands to lose, a risky action that tests the clue, and the physical evidence that proves the answer. Respect the supplied ending. No coincidence, last-minute new character, dream, moral or unexplained magic. Write THREE very different opening statements under 11 words each: a costly action, an impossible-looking contradiction, and a strange rule. Each should make the viewer ask WHY. Start with a concrete person or object. Keep the answer hidden. Brief: """+topic
    plan=generate(q,prompt,dict(answer=0,clue=0,stakes=0,test=0,proof=0,hooks=3))
    hooks=list(dict.fromkeys(h.strip(' “”"') for h in plan.pop('hooks')))
    original=source_hooks(topic)
    hooks=list(dict.fromkeys(original+hooks))
    hooks.sort(key=lambda h:score(h,topic,plan)+(5 if h in original else 0),reverse=True)
    good=[h for h in hooks if score(h,topic,plan)>=0 and not h.endswith((' and',' the',' for'))]
    hooks=(good or hooks)[:3]
    return plan,hooks

def check(parts,topic):
    issues=flags(parts)
    if any(re.match(r'^(name|character|speaker):',s,re.I) for s in parts):issues.append('Replace placeholder speakers with real dialogue or plain narration.')
    if not anchors(topic)&anchors(' '.join(parts)) and anchors(topic):issues.append('The draft may have lost the premise.')
    if re.search('lesson|moral|learned that|from that day|realized that|and so,|turns out',parts[-1],re.I):issues.append('Replace the closing explanation with evidence.')
    if len(parts)>10:
        ending=re.split(r'(?<=[.!?])\s+',topic)[-1]
        content=anchors(ending)-anchors(parts[0])
        if len(content)>=3 and re.search(r'\b(secretly|actually|turns out|because|reveals?|ending|really|twist)\b',ending,re.I) and len(content&anchors(' '.join(parts[-5:])))<2:
            issues.append('Restore the supplied ending in the final lines.')
        if len(anchors(parts[0]))>=2 and not anchors(parts[0])&anchors(' '.join(parts[-6:])):
            issues.append('Return to the opening clue in the final scene.')
        if sum(bool(re.search(r'\b(heart raced|mind racing|mind raced|eyes widened|wondered|felt a chill)\b',v,re.I)) for v in parts)>1:issues.append('Replace stock reactions with actions.')
    if len(words(parts[0]))>13:issues.append('Shorten the opening.')
    return issues

def compose(q,generate,report):
    report('Writing three openings and planning the reveal')
    plan,hooks=develop(q,generate)
    hooks=[h for h in hooks if h.strip()] or [q['topic'][:110]]
    opening=hooks[0]
    if opening[-1] not in '.!?':opening+='.'
    q.update(storyPlan=plan,alternatives=hooks)
    if score(opening,q['topic'],plan)<0:
        q.update(script='',reviewNotes='Try a shorter, more concrete first sentence for this idea.')
        return [q['reviewNotes']]
    sections=4 if q['format']=='Wide' else 1
    parts=[opening]
    for i in range(sections):
        report(f'Writing scene sequence {i+1} of {sections}')
        prompt="""Write the NEXT 17 lines of an English animated story, about 165 spoken words. The opening has already been recorded. Continue immediately without repeating it. Each line must add a new fact, action or reaction. Give a reason to care by line two. Make the obvious explanation seem true, then break it with a visible clue. Make the hero risk something to test it. Use concrete physical action, short natural sentences, contractions and varied rhythm. Two characters maximum. Narration is plain text. Only direct dialogue starts with the actual speaker name followed by a colon. Never write the literal label Name. No scene labels, numbering or camera directions. Prefer visible objects such as a key, watch, letter, phone, book, coin or box where appropriate. """ 
        prompt+=('Pay off the opening with the planned proof in the last two lines. Stop there.' if i==sections-1 else 'This is an early act. End with a discovery but preserve the final secret.')
        prompt+='\nAlready spoken: '+' '.join(parts[-17:])+'\nThe following brief overrides all suggestions. Do not invent a detective or magic. Preserve the ending exactly in meaning. Brief: '+q['topic'][:2000]
        if len(words(q['topic']))<15:prompt+='\nOutline: '+json.dumps(plan)
        best=None
        for attempt in range(2):
            result=generate(q,prompt,dict(title=0,lines=17))
            draft=parts+[v.strip() for v in result['lines']]
            errors=check(draft,q['topic']) if i==sections-1 else flags(draft)
            if score(opening,q['topic'],plan)<0:errors.append('Opening needs a sharper hook.')
            if best is None or len(errors)<len(best[1]):best=(draft,errors,result['title'])
            if not errors:break
            report('Writing a revision for continuity')
            prompt+='\nFix these problems in the continuation: '+' '.join(errors[:4])
        parts,issues,title=best
        if not i:q['title']=title[:85]
    q['script']='\n'.join(parts)
    q['reviewNotes']='\n'.join(issues)
    return issues

