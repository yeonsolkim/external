# Macros

Short commands for the posts' formulas, written as in a LaTeX preamble. In a post, `$\hom(V, W)$` shows as $\operatorname{Hom}(V, W)$.

Obsidian writes each macro out in a post when the post comes into Reading view (the Math Preview plugin), and Preview and Publish write out whatever is left, with the formulas' layout (`scripts/format_math.py`). So a post holds the long form, in Obsidian as on the site.

- Put one `\newcommand` on a line, in a `latex` code block. A macro takes no arguments, and it may use another macro.
- `\end{…}`, `\tag{…}` and `\tag*{…}` keep their LaTeX meaning. Only a bare `\end` or `\tag` is the macro.
- A name the posts already use with another meaning changes those formulas too, and a changed formula is narrated again. That is why `\phi` is no macro: 96 formulas use it for ϕ.
- The Text Replacement plugin keeps no Tab replacement under the name of a macro.

## Operator names

```latex
\newcommand{\exterior}{\operatorname{ext}}
\newcommand{\interior}{\operatorname{int}}
\newcommand{\Re}{\operatorname{Re}}
\newcommand{\Im}{\operatorname{Im}}
\newcommand{\span}{\operatorname{span}}
\newcommand{\cl}{\operatorname{cl}}
\newcommand{\supp}{\operatorname{supp}}
\newcommand{\hom}{\operatorname{Hom}}
\newcommand{\ker}{\operatorname{ker}}
\newcommand{\im}{\operatorname{im}}
\newcommand{\id}{\operatorname{id}}
\newcommand{\null}{\operatorname{null}}
\newcommand{\rank}{\operatorname{rank}}
\newcommand{\dom}{\operatorname{dom}}
\newcommand{\end}{\operatorname{End}}
\newcommand{\sub}{\operatorname{Sub}}
\newcommand{\ob}{\operatorname{Ob}}
\newcommand{\Mat}{\operatorname{Mat}}
\newcommand{\tr}{\operatorname{tr}}
\newcommand{\sgn}{\operatorname{sgn}}
\newcommand{\adj}{\operatorname{adj}}
\newcommand{\diag}{\operatorname{diag}}
\newcommand{\proj}{\operatorname{proj}}
\newcommand{\coker}{\operatorname{coker}}
\newcommand{\codim}{\operatorname{codim}}
\newcommand{\ch}{\operatorname{ch}}
\newcommand{\diam}{\operatorname{diam}}
\newcommand{\ord}{\operatorname{ord}}
\newcommand{\lcm}{\operatorname{lcm}}
\newcommand{\gl}{\operatorname{GL}}
\newcommand{\aut}{\operatorname{Aut}}
\newcommand{\inn}{\operatorname{Inn}}
\newcommand{\sym}{\operatorname{Sym}}
\newcommand{\stab}{\operatorname{Stab}}
\newcommand{\orb}{\operatorname{Orb}}
\newcommand{\syl}{\operatorname{Syl}}
\newcommand{\cod}{\operatorname{cod}}
\newcommand{\colim}{\operatorname{colim}}
\newcommand{\nat}{\operatorname{Nat}}
\newcommand{\fun}{\operatorname{Fun}}
\newcommand{\fv}{\operatorname{FV}}
\newcommand{\th}{\operatorname{Th}}
\newcommand{\var}{\operatorname{Var}}
\newcommand{\Mod}{\operatorname{Mod}}
\newcommand{\Top}{\operatorname{Top}}
```

## Sets and superscripts

```latex
\newcommand{\R}{\mathbb{R}}
\newcommand{\Q}{\mathbb{Q}}
\newcommand{\Z}{\mathbb{Z}}
\newcommand{\N}{\mathbb{N}}
\newcommand{\C}{\mathbb{C}}
\newcommand{\F}{\mathbb{F}}
\newcommand{\pint}{\mathbb Z^{+}}
\newcommand{\inv}{^{-1}}
\newcommand{\op}{^{\mathrm{op}}}
\newcommand{\tp}{^{\mathsf{T}}}
```

## Symbols

```latex
\newcommand{\empty}{\varnothing}
\newcommand{\seq}{\subseteq}
\newcommand{\-}{\setminus}
\newcommand{\dotcup}{\mathbin{\dot{\cup}}}
\newcommand{\join}{\vee}
\newcommand{\meet}{\wedge}
\newcommand{\normal}{\trianglelefteq}
\newcommand{\by}{\times}
\newcommand{\star}{\,\unicode{x2606}\,}
\newcommand{\Alpha}{\mathrm{A}}
\newcommand{\Beta}{\mathrm{B}}
```

## Words

```latex
\newcommand{\and}{\quad \text{and} \quad}
\newcommand{\or}{\quad \text{or} \quad}
\newcommand{\where}{\quad \text{where} \quad}
\newcommand{\if}{\text{if }}
\newcommand{\st}{\text{ such that }}
\newcommand{\lhs}{\text{LHS}}
\newcommand{\rhs}{\text{RHS}}
```
