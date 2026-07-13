import pygetwindow as gw

windows = gw.getAllWindows()
for i, w in enumerate(windows):
    if w.title and len(w.title) > 0:
        if 'okey' in w.title.lower() or '101' in w.title.lower():
            print(f"{i}: {w.title}")
            print(f"   Rect: left={w.left}, top={w.top}, width={w.width}, height={w.height}")
