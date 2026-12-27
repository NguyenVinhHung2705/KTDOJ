"""Run with docker compose run --rm --no-deps judge python check_submissions.py."""
from language_checks import SOURCES, check
from worker import RUNTIMES, grade

# Exercise the actual verdicts and resource measurements produced by DMOJ.
LOOPS = {
    "CPP17": "int main(){for(;;){}}",
    "C11": "int main(void){for(;;){}}",
    "PY3": "while True: pass",
    "JAVA": "public class Main {public static void main(String[] a){while(true){}}}",
    "RUST": "fn main(){loop{}}",
    "PAS": "begin while true do begin end; end.",
}
FAILURES = {
    "CPP17": "int main(){return 1;}",
    "C11": "int main(void){return 1;}",
    "PY3": "raise ValueError()",
    "JAVA": "public class Main {public static void main(String[] a){throw new RuntimeException();}}",
    "RUST": "fn main(){panic!();}",
    "PAS": "begin halt(1); end.",
}
MEMORY = {
    "CPP17": "volatile char a[67108864]; int main(){for(int i=0;i<67108864;i+=4096)a[i]=1;}",
    "C11": "volatile char a[67108864]; int main(void){for(int i=0;i<67108864;i+=4096)a[i]=1;}",
    "PY3": "print(len(bytearray(67108864)))",
    "JAVA": "public class Main {public static void main(String[] a){System.out.println(new byte[67108864].length);}}",
    "RUST": 'fn main(){let v=vec![1u8;67108864];println!("{:?}",v.iter().map(|x|*x as u64).sum::<u64>());}',
    "PAS": "var a:array[1..67108864] of byte; begin fillchar(a,sizeof(a),1); writeln(a[1]); end.",
}


def main():
    assert SOURCES.keys() == RUNTIMES.keys()
    for lang, source in SOURCES.items():
        assert check(grade, lang, source)[0] == "AC"
        assert check(grade, lang, source, memory=256, expected="0\n")[0] == "WA"
        assert check(grade, lang, source, preview=True)[1].strip() == "3000000001"
        assert check(grade, lang, "syntax error !!!")[0] == "CE"
        family = "CPP17" if lang.startswith("CPP") else lang
        assert check(grade, lang, LOOPS[family])[0] == "TLE"
        assert check(grade, lang, FAILURES[family])[0] in ("RTE", "IR")
        # Some runtimes abort on allocation failure before exceeding resident memory.
        assert check(grade, lang, MEMORY[family])[0] in ("MLE", "RTE", "IR")


if __name__ == "__main__":
    main()
