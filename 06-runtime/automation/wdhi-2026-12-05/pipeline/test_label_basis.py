import sys
sys.path.insert(0, r'E:/1.知识蒸馏系统/My-Agent/scripts')
from validate_body_template import label_issues

text = 'label: "某通称机构"\nprovenance:\n- citation: "x"\n  locator: "行 5"\n  quote: "……开设了一家印刷社……"\n'

# 1) 无 label_basis：应 FAIL
doc1 = {'label': '某通称机构',
        'provenance': [{'citation': 'x', 'locator': '行 5',
                        'quote': '……开设了一家印刷社……'}],
        'summary': '源文述及该印刷社。 依据：行 5'}
f1, w1 = label_issues(doc1, text, 'test:1', 'institution')
print('无标记 ->', 'FAIL' if f1 else 'no-fail', '| warn', len(w1))

# 2) 标了 label_basis 但正文没写「源文未给专名」：应 FAIL
doc2 = {'label': '某通称机构',
        'provenance': [{'citation': 'x', 'locator': '行 5',
                        'quote': '……开设了一家印刷社……',
                        'label_basis': '编者概括'}],
        'summary': '源文述及该印刷社。 依据：行 5'}
f2, w2 = label_issues(doc2, text, 'test:2', 'institution')
print('标记但缺注明 ->', 'FAIL' if f2 else 'no-fail', '|', (f2 or w2)[:1])

# 3) 标记 + 正文含「源文未给专名」：应只 warn
doc3 = {'label': '某通称机构',
        'provenance': [{'citation': 'x', 'locator': '行 5',
                        'quote': '……开设了一家印刷社……',
                        'label_basis': '编者概括'}],
        'summary': '源文未给专名，本卡 label 取编者概括名，该处原文作：“……开设了一家印刷社……”。 依据：行 5'}
f3, w3 = label_issues(doc3, text, 'test:3', 'institution')
print('标记+注明 ->', 'FAIL' if f3 else 'no-fail', '|', (w3 or [''])[0][:60])

# 4) 逐字 label 不受影响
doc4 = {'label': '印刷社',
        'provenance': [{'citation': 'x', 'locator': '行 5',
                        'quote': '……开设了一家印刷社……'}],
        'summary': '源文述及印刷社。 依据：行 5'}
f4, w4 = label_issues(doc4, text, 'test:4', 'institution')
print('逐字 ->', 'FAIL' if f4 else 'no-fail', '| warn', len(w4))
