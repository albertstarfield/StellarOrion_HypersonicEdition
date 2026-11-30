"""Move the governing-equations derivation chain from Chapter 3 to Chapter 2.

Run from any cwd; edits only the canonical thesis tree. Backs up each edited
file first and verifies its backup exists before writing.
"""
from pathlib import Path
import shutil
import re

ROOT = Path('/Users/albertstarfield/Documents/NeoSchool14/for_someone/StellarOrion_HypersonicEdition/ProgressReport/CurrentThesisFinalReport')
CH2 = ROOT / 'chapter_02_literature_review.tex'
CH3 = ROOT / 'chapter_03_methodology.tex'
STAMP = 'bak_govmove_20261130'

for p in (CH2, CH3):
    backup = ROOT / 'artifacts' / (p.name + '.' + STAMP)
    shutil.copy2(p, backup)
    assert backup.exists() and backup.stat().st_size > 0, backup
    print('BACKUP', backup, backup.stat().st_size)

ch3 = CH3.read_text(encoding='utf-8').splitlines(keepends=True)
ch2 = CH2.read_text(encoding='utf-8').splitlines(keepends=True)

# --- Extract the exact Chapter 3 derivation-chain block (source lines 33-77) ---
start = next(i for i, l in enumerate(ch3) if l.strip() == r'\subsection{Derivation Chain}')
end = next(i for i, l in enumerate(ch3) if l.startswith('Each layer is anchored by the theory anchors'))
block = ch3[start:end + 1]
print('BLOCK_SOURCE_LINES', start + 1, end + 1, 'COUNT', len(block))
assert len(block) == 45
assert sum(r'\label{fig:governing_equations}' in l for l in block) == 1

# Wording-only updates required by the move (no equation/citation changes).
repl = {
    r'\subsection{Derivation Chain}': r'\subsection{Derivation Chain and Governing Equations}',
    'stated and derived in Chapter~2 and Appendix~E (Eq.~\\eqref{eq:boltzmann}). This chapter does not restate it: the procedure below applies it through the DSMC solver.':
        'treated earlier in this chapter (Sec.~\\ref{sec:boltzmann_lit}) and stated with its collision integral in Appendix~E (Eq.~\\eqref{eq:boltzmann}). Chapter~3 applies it through the DSMC solver.',
    'provides a stochastic solution to the Boltzmann equation of Chapter~2.':
        'provides a stochastic solution to the Boltzmann equation reviewed above in this chapter (Sec.~\\ref{sec:boltzmann_lit}).',
    'uses the Sutton--Graves correlation stated in Chapter~2 (Eq.~\\eqref{eq:sutton_graves_lit})~\\cite{sutton1971gravesh}; the procedure evaluates it at the design-box nose radius, and the formula is not repeated here.':
        'uses the Sutton--Graves correlation stated above (Sec.~\\ref{sec:sutton_graves_lit}, Eq.~\\eqref{eq:sutton_graves_lit})~\\cite{sutton1971gravesh}; the procedure evaluates it at the design-box nose radius, and the correlation is not re-derived here.',
    'Each layer is anchored by the theory anchors in Table~\\ref{tab:theory_anchors}.':
        'Each layer is anchored by the theory anchors listed in Chapter~3, Table~\\ref{tab:theory_anchors}.',
}
new_block = []
for line in block:
    out = line
    for old, new in repl.items():
        if old in out:
            out = out.replace(old, new)
            print('REWORD', old[:70], '->', new[:70])
    new_block.append(out)
    if out.strip() == r'\subsection{Derivation Chain and Governing Equations}':
        new_block.append('\\label{sec:derivation_chain}\n')
# The subsection line gained a label line: the list grew by one entry.
assert len(new_block) == len(block) + 1

# Two new section labels in Chapter 2 for the moved text's cross-references.
def add_label_after(lines, heading, label):
    i = next(k for k, l in enumerate(lines) if l.strip() == heading)
    assert not any(label in l for l in lines), 'label already exists: ' + label
    lines.insert(i + 1, '\\label{' + label + '}\n')
    print('NEW_LABEL', label, 'after line', i + 1)

add_label_after(ch2, r'\section{Kinetic Theory and the Boltzmann Equation}', 'sec:boltzmann_lit')
add_label_after(ch2, r'\subsection{Stagnation Point Heating: The Sutton--Graves Correlation}', 'sec:sutton_graves_lit')

# Insert the whole moved block into "Construction of the Analysis Framework",
# directly after the existing layer-sequence prose and before the next subsection.
anchor = next(i for i, l in enumerate(ch2) if l.strip() == r'\subsection{Anchor-to-Layer Mapping}')
ch2[anchor:anchor] = new_block + ['\n']
print('INSERT_CH2_AT', anchor + 1)

# Sync Ch2 line that described the governing figure as Chapter 3 content.
for i, l in enumerate(ch2):
    old = 'The figures and equations introduced in Chapter~3 are the operational statement of the construction summarised here.'
    if old in l:
        ch2[i] = l.replace(old, 'The governing-equation chain itself is given in Sec.~\\ref{sec:derivation_chain} above; the figures and equations introduced in Chapter~3 are the operational statement of the construction summarised here.')
        print('SYNC_CH2_LINE', i + 1)

# Replace the removed Ch3 block with an explicit pointer, not a silent deletion.
pointer = [
    'The governing equations and the derivation chain from kinetic theory to optimisation are presented in Chapter~2, Sec.~\\ref{sec:derivation_chain} and Figure~\\ref{fig:governing_equations}.\n',
    'This chapter applies them and does not repeat them.\n',
    '\n',
]
ch3[start:end + 1] = pointer
print('CH3_POINTER_AT', start + 1)

CH2.write_text(''.join(ch2), encoding='utf-8')
CH3.write_text(''.join(ch3), encoding='utf-8')

# Post-conditions.
c2, c3 = CH2.read_text(encoding='utf-8'), CH3.read_text(encoding='utf-8')
assert c2.count(r'\subsection{Derivation Chain and Governing Equations}') == 1
assert c3.count(r'\subsection{Derivation Chain') == 0
assert c2.count(r'\label{fig:governing_equations}') == 1
assert c3.count(r'\label{fig:governing_equations}') == 0
assert c2.count(r'\label{sec:derivation_chain}') == 1
labels = re.findall(r'\\label\{([^}]+)\}', c2 + c3)
dups = {k for k in labels if labels.count(k) > 1}
assert not dups, 'duplicate labels: ' + str(dups)
print('POST labels', len(labels), 'duplicates', dups)
print('POST ch2 lines', len(ch2), 'ch3 lines', len(ch3))
