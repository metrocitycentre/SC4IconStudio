from pathlib import Path
p=Path(__file__).resolve().parents[1]/'assets/theme'
icons={
'mountain':'<path d="M3 20l6-11 4 6 3-5 5 10z M7 13l2-4 3 5"/>',
'image':'<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8" cy="9" r="1.5"/><path d="M4 18l6-6 4 4 3-3 4 5"/>',
'sparkle':'<path d="M10 3l1.8 5.2L17 10l-5.2 1.8L10 17l-1.8-5.2L3 10l5.2-1.8z M19 14l1 3 3 1-3 1-1 3-1-3-3-1 3-1z"/>',
'settings':'<path d="M9 3h6l1 3 3 1 2 5-2 5-3 1-1 3H9l-1-3-3-1-2-5 2-5 3-1z"/><circle cx="12" cy="12" r="3"/>',
'mail':'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M4 7l8 6 8-6"/>',
'info':'<circle cx="12" cy="12" r="9"/><path d="M12 11v6 M12 7v1"/>',
'refresh':'<path d="M20 8a8 8 0 0 0-14-2L3 9 M3 4v5h5 M4 16a8 8 0 0 0 14 2l3-3 M21 20v-5h-5"/>',
'save':'<path d="M12 3v12 M7 10l5 5 5-5 M4 17v4h16v-4"/>',
'folder':'<path d="M3 7V5h7l2 3h9v12H3z"/>'
}
for name,body in icons.items():
 (p/(name+'.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#F4F8FF" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+body+'</svg>')
