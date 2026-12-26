from pathlib import Path
import nbformat as nb

def doc(s):return nb.v4.new_markdown_cell(s)
def code(s):return nb.v4.new_code_cell(s)
src=Path('train.py').read_text(encoding='utf-8-sig').split("if __name__")[0]
p1,rest=src.split('def features(')
p2,p3=rest.split('def fit(')
book=nb.v4.new_notebook(metadata={'kernelspec':dict(display_name='Python 3',language='python',name='python3')})
book.cells=[
doc("""# Same Spot • Which photo brings us back?
**PetFinder.my AI Fur Good · IL LABS**

A family has an adoption-day photo and six recent portraits. Which recent picture is worth trying first on an anniversary card? Our fundraising hypothesis is that a personal card creates a good moment to invite a voluntary gift to PetFinder.my. This notebook tests a narrower claim about ordering photos. It does not estimate donations or identify individual animals.

Everything runs offline on CPU using NumPy and Matplotlib. No PetFinder.my calls, user uploads or external datasets. The procedural images shown here are deliberately schematic. The two-by-two sample photo sheet in the product is AI-generated and was never used for fitting.

## 1  ·  An observable proxy for visual continuity

Each album shares fur, face proportions and markings. A mildly centered first picture is followed by six candidates with random tilt, translation, scale, lighting, blur, background, partial obstruction and a simplified yaw. Our oracle uses six hidden projected landmarks (two eyes, nose, lower muzzle, two sides of the face). Loss equals mean normalized displacement plus penalties for blur and occlusion. This is an engineered geometric preference, not a label from people.

Every group is sampled independently. Fit, tuning and evaluation use disjoint random seeds and do not share identities. Test cases still come from the same renderer, so a generalization claim on real photos would be unwarranted."""),
code(p1.strip()),
code("""import matplotlib.pyplot as plt
demo,loss,_,_=draw(21,3)
def contact(rows, losses, model_scores=None):
    fig,axes=plt.subplots(len(rows),K+1,figsize=(14,2.15*len(rows)),squeeze=False)
    for i,axrow in enumerate(axes):
        target=losses[i].argmin()+1
        for j,ax in enumerate(axrow):
            ax.imshow(rows[i,j],cmap='copper',vmin=0,vmax=255)
            ax.set_axis_off()
            title='First day' if not j else f'{j}  |  {losses[i,j-1]:.3f}'
            color='#152D32'
            if j==target:title+='  *'
            if model_scores is not None and j==model_scores[i].argmax()+1:
                color='#bb491a'
                title+='  pick'
            ax.set_title(title,fontsize=10,color=color,weight='bold')
    fig.tight_layout()
    plt.show()
contact(demo,loss)"""),
doc("""The asterisk marks the lowest-loss candidate. Lower is better.

## 2  ·  What a browser can actually see

The model sees a 40 × 40 grayscale image per picture. Within five fixed windows (full frame, center, left, right, lower center), we compare local brightness correlation, edge magnitude correlation, directional gradient agreement, relative edge energy and candidate sharpness. The coordinates are image regions, not predicted eyes. The model receives no identity, filename, generator settings, keypoints, intent or payment data."""),
code('def features('+p2.rstrip()),
doc("""## 3  ·  Ranking and controls

We fit a linear pairwise ranker by centering features and targets within an album. For fixed album size this minimizes the sum of all squared pairwise residual differences up to a constant penalty scale. The higher score wins. Regularization minimizes mean excess loss on the tuning split. Baselines include upload order, sharpness only and two grayscale correlations.

Top-1 checks whether the best proxy match appears first. Top-3 checks if it is anywhere on the shortlist. Regret measures how much extra normalized loss the top pick introduces. We resample whole test albums for a descriptive percentile interval. The interval captures sampling variation in this simulator alone."""),
code('def fit('+p3.rstrip()),
code("""data,test,scores=evaluate()
x,y,cats,occ,imgs=test
assert x.shape==(360,6,25)
assert np.isfinite(scores).all()
assert len(data['weights'])==25
assert all(len(set(range(seed,seed+count,30)) & set(range(seed2,seed2+count2,30)))==0
           for name,seed,count in SPLITS for name2,seed2,count2 in SPLITS if name!=name2)
names=list(data['test'])
a,b=zip(*[row[:2] for row in data['test'].values()])
fig,ax=plt.subplots(figsize=(10,3.8))
pos=np.arange(len(names))
ax.barh(pos-.18,b,height=.33,color='#eccaa3',label='Top 3')
ax.barh(pos+.18,a,height=.33,color='#215052',label='Top 1')
ax.set_yticks(pos,labels=names)
ax.set_xlim(0,100)
ax.legend(loc='lower right')
ax.set_xlabel('Albums with the lowest-loss match in the selection (%)')
ax.set_title('360 held-out procedural albums • 6 candidates each')
plt.show()"""),
doc("""## 4  ·  Inspect the misses
These are the two largest regrets, chosen mechanically. The orange title denotes the model pick and an asterisk denotes the proxy winner."""),
code("""regret=y[np.arange(len(y)),scores.argmax(axis=1)]-y.min(axis=1)
worst=np.argsort(-regret)[:2]
contact(imgs[worst],y[worst],scores[worst])
print('Worst excess losses',regret[worst])"""),
doc("""Background contrast, lighting and occlusion can outweigh the face. The model neither detects a pet nor checks that the two photos show the same animal. Pictures with several subjects, poor contrast, or different surroundings can mislead it. We therefore show the other photos, offer two-point alignment, and keep a side-by-side option. An aligned portrait uses only a similarity transform and cropping. It never invents fur or facial detail.

Before broad rollout, ask consenting pet owners to rate matched pairs blind. Split by household and hold out captures from new devices. Compare top-3 preference, completion, manual overrides and contributions against a non-ranked studio. A proper donation test would require recipient-approved payment records, refund adjustments and consent. Site traffic alone cannot verify a gift.

## 5  ·  Browser artifact and monthly sensitivity
The next cell exports the coefficient file used by the static app. The fundraising scenario in Malaysian ringgit assumes a flat monthly operating provision of RM40 and illustrative processing of 3% plus RM1 per gift, with a 2% refund allowance. These are planning assumptions, not measured fees or commitments. The product does not collect payment details or take a share."""),
code("""Path('model.js').write_text('window.SameSpotModel='+json.dumps(data,indent=2)+';\\n',encoding='utf-8')
print('Model bytes',Path('model.js').stat().st_size)
for conversion in [.005,.02,.05]:
    count=1000*conversion
    gross=20*count
    net=gross*(1-.03-.02)-count
    print(f'{conversion:.1%} assumed | gross RM{gross:.0f} | recipient RM{net:.0f} | after running costs RM{net-40:.0f}')""")
]
nb.write(book,'Same-Spot.ipynb')

