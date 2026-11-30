import win32com.client as win32
import pathlib, shutil, sys

base = pathlib.Path(r'c:/Users/Lenovo/WorkBuddy/数境/汇报/minimal-redesign')
pptx = base / '数境-极简改版提案.pptx'
outdir = base / 'preview'
if outdir.exists():
    shutil.rmtree(outdir)
outdir.mkdir(parents=True)

app = win32.Dispatch('PowerPoint.Application')
pres = app.Presentations.Open(str(pptx), WithWindow=False)
pres.Export(str(outdir), 'PNG', 1600, 900)
pres.Close()
app.Quit()

files = sorted(outdir.glob('*.PNG')) + sorted(outdir.glob('*.png'))
print(len(files))
for f in files:
    print(f.name)
