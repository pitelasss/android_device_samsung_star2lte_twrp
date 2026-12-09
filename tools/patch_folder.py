#!/usr/bin/env python3
"""Show Advanced > "Change TWRP folder" on unencrypted /data too.

Stock TWRP only lists it when tw_is_decrypted=1, so on ROMs that don't encrypt
/data (DuhanROM) the option is never shown. Add a second copy of the list item
that shows when tw_is_encrypted=0. The two never show together (decrypted
implies encrypted).

Usage: patch_folder.py <bootable/recovery>
"""
import glob, os, re, sys

root = sys.argv[1]
pat = re.compile(
    r'(?P<ind>[ \t]*)<listitem name="\{@change_twrp_folder_btn=Change TWRP folder\}">\s*\n'
    r'\s*<condition var1="tw_is_decrypted" var2="1"/>\s*\n'
    r'(?P<rest>(?:.*\n)*?)'
    r'(?P=ind)</listitem>\n')
done = 0
for f in sorted(glob.glob(os.path.join(root, 'gui/theme/*/*.xml'))):
    s = open(f).read()
    if 'tw_is_encrypted" var2="0"/>\n' in s and 'change_twrp_folder_btn' in s and s.count('change_twrp_folder_btn=Change TWRP folder}">') > 1:
        print('already patched:', f); done += 1; continue
    m = pat.search(s)
    if not m:
        continue
    block = m.group(0)
    extra = block.replace('<condition var1="tw_is_decrypted" var2="1"/>',
                          '<condition var1="tw_is_encrypted" var2="0"/>')
    s = s[:m.end()] + extra + s[m.end():]
    open(f, 'w').write(s)
    print('patched:', f); done += 1
if not done:
    sys.exit('patch_folder: "Change TWRP folder" list item not found')
