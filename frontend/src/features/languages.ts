export const languages = {
  CPP17: {
    label:'C++17', extension:'.cpp', example:'ios::sync_with_stdio(false);\ncin.tie(nullptr);',
    template:'#include <iostream>\nusing namespace std;\n\nint main() {\n\t\n\treturn 0;\n}\n',
  },
  PY3: {
    label:'Python 3', extension:'.py', example:'import sys\ninput = sys.stdin.readline',
    template:'# Python 3\n',
  },
  C11: {
    label:'C11', extension:'.c', example:'int n;\nscanf("%d", &n);',
    template:'#include <stdio.h>\n\nint main(void) {\n\t\n\treturn 0;\n}\n',
  },
  JAVA: {
    label:'Java 17', extension:'.java', example:'BufferedReader br = new BufferedReader(new InputStreamReader(System.in));',
    template:'import java.io.*;\nimport java.util.*;\n\npublic class Main {\n\tpublic static void main(String[] args) throws IOException {\n\t\t\n\t}\n}\n',
  },
  RUST: {
    label:'Rust 2021', extension:'.rs', example:'let mut input = String::new();\nio::stdin().read_line(&mut input).unwrap();',
    template:'use std::io::{self, Read};\n\nfn main() {\n\tlet mut input = String::new();\n\tio::stdin().read_to_string(&mut input).unwrap();\n\t\n}\n',
  },
  PAS: {
    label:'Pascal', extension:'.pas', example:'readln(n);\nwriteln(n);',
    template:'program Solution;\n\nbegin\n\t\nend.\n',
  },
} as const

export type Language = keyof typeof languages
export const codes = Object.keys(languages) as Language[]
// Each C++ dialect has its own judge executor but shares the existing C++ editor and draft.
export const cppCompilers = ['CPP17','CPP23','CPP20','CPP14','CPP11','CPP03'] as const
export type Compiler = Language | typeof cppCompilers[number]
export const compilers:Compiler[] = [...cppCompilers,...codes.filter(code=>code!=='CPP17')]
export const editorLanguage = (code:Compiler):Language => code.startsWith('CPP')?'CPP17':code as Language
export const acceptedFiles = codes.map(code=>languages[code].extension).join(',')
export const languageName = (code:string)=>/^CPP\d\d$/.test(code)?'C++'+code.slice(3):languages[code as Language]?.label ?? code
export const extensionFor = (code:string)=>languages[editorLanguage(code as Compiler)]?.extension ?? '.txt'

export function perLanguage<T>(value:(lang:Language)=>T) {
  return Object.fromEntries(codes.map(lang=>[lang,value(lang)])) as Record<Language,T>
}
