from pathlib import Path
import json,sys
base=Path('MoonCut')
episodes={
'film':('How to Steal the Moon With a Camera','night-file','Storyteller',"""hero|You see that lighthouse? I'm going to make the Moon big enough to swallow it.
near|One rule. I can't change the size of the lighthouse in the final picture.
close|And no, I'm not going to paste in a bigger Moon.
choice|So, where would you put the camera? Right by the tower, or way back across the water?
near|Let's start here. Look at the little gap between the roof and the Moon.
push|If I zoom in now, the Moon gets bigger. Beautiful.
push|Except, uh... where did the lighthouse go?
near|The lens enlarged everything. I need the tower to shrink first.
back|So let's back up. Keep your eye on the roof.
far|See that? The lighthouse just got tiny. The Moon hardly moved.
map|Here's why. Imagine the lighthouse is a hundred metres from you.
map|Walk back another two hundred, and you've tripled your distance from it.
far|So now, it takes up about a third as much height in your picture.
space|But the Moon? That's hundreds of thousands of kilometres away.
space|Move two hundred metres on that scale, and the difference is practically nothing.
zoom|Now, from this new spot, bring the lighthouse back up to its original height.
reveal|There. Same tower, same height in the frame. And a Moon three times as wide.
split|Let's put the two pictures together. Check the roof against the line.
split|This is the part I love. The zoom gets all the credit. The walk did the trick.
city|Okay, but that leaves a much stranger question.
city|Why does the Moon sometimes look enormous when you're standing still, without a camera?
rise|You watch it rise above the buildings. It looks close enough to touch.
high|Come back a couple of hours later, and somehow, it's shrunk.
test|Here's a bet. Take those two pictures with the same lens, at exactly the same zoom.
match|Measure across each Moon. The widths will be almost identical.
rails|Don't believe your eyes can do that? Pick the longer gold bar.
rails|Top one? Bottom one? All right, watch the ends.
guide|They're equal. The tracks changed how you read the distance.
city|A skyline might play a similar trick. But we still don't have a complete explanation for the Moon illusion.
orbit|And yes, a supermoon really can look bigger. That's a different comparison, on different nights, as the Moon's distance changes.
hero|So if you want this shot, pick your landmark first. Find a clear view from much farther away.
reveal|Wait for the Moon to line up. Then zoom in.
split|And if somebody asks how you got the Moon that big, tell them exactly how far you walked."""),
'short1':('How to Make the Moon Three Times Bigger','deep-dive','Spark',"""hero|Want a Moon this big? Don't touch the zoom. Not yet.
near|First, frame the lighthouse. Remember how tall it looks.
back|Now, triple your distance from the tower.
far|The tower shrinks. The Moon? Barely a difference.
zoom|Okay, now zoom in. Stop when the roof hits the line.
split|Same lighthouse, same height. But the Moon's three times as wide.
hero|The trick was where you stood."""),
'short2':('Did the Moon Just Shrink?','night-file','Velvet',"""city|Ever seen a Moon so big, you stopped walking?
high|Then, a couple of hours later... where did that giant Moon go?
test|Next time, take two photos. Same lens, same zoom. Don't crop them.
match|Slide one over the other. Look at the edges.
match|Almost a perfect match. So why did it look so different?
rails|Your brain uses clues about distance. Even these two bars can look different.
guide|They're identical. The Moon illusion, though? We still haven't completely figured it out."""),
'reel1':('Which Bar Is Longer? Take the Train Track Test','deep-dive','Spark',"""rails|Quick. Which gold bar is longer? Top, or bottom?
rails|Lock in your answer. I'm going to take away the tracks.
guide|Look at that. The ends line up. Exactly.
rails|Those rails make the top bar look farther away. And that can make it look bigger.
city|A skyline might do something similar to the rising Moon.
guide|Be honest. Which one did you pick?"""),
'reel2':('The Moon Photo Mistake I Would Fix First','night-file','Storyteller',"""push|I tried to get a giant Moon behind this lighthouse. And, well... I lost the lighthouse.
near|Here's what I should've done. Leave the zoom alone.
back|Walk back until the tower looks tiny.
far|See how the Moon stayed almost exactly the same size?
zoom|Now bring them both in together.
reveal|Oh, that's better. The secret to this close up, was getting farther away.""")}
def project(n):
    title,theme,voice,raw=episodes[n]
    scenes=[l.split('|',1) for l in raw.splitlines()]
    return dict(title=title,topic='Moon illusion and camera perspective',theme=theme,voice=voice,speed=1.0,music='Drift',format='Wide' if n=='film' else 'Short',description='A simulated camera experiment with a lighthouse, an optical puzzle and the Moon. Try comparing two moonrise photos with the same lens and zoom.',script='\n'.join(s for t,s in scenes),lines=[s for t,s in scenes],shots=[t for t,s in scenes],episode=n)
if __name__=='__main__':
    for name in episodes:
        d=base/name;d.mkdir(parents=True,exist_ok=True)
        (d/'project.json').write_text(json.dumps(project(name),indent=2))
