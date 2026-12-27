"""Check the actual compiler, sandbox and checker before advertising a runtime."""
import logging
import socket
from time import monotonic

from judge_bridge.attempt import Attempt
from judge_bridge.cases import PROFILE, digest
from judge_bridge.protocol import receive_packet

# Require the requested dialect, not just a working g++ binary. GCC 12 implements draft C++23.
CPP_CHECKS = {
    "CPP03": "== 199711L", "CPP11": "== 201103L", "CPP14": "== 201402L",
    "CPP17": "== 201703L", "CPP20": "== 202002L", "CPP23": "> 202002L",
}
SOURCES = {
    **{code: f"#if !(__cplusplus {condition})\n#error Wrong C++ standard\n#endif\n"
       "#include <iostream>\nint main(){long a,b;std::cin>>a>>b;std::cout<<a+b;}"
       for code, condition in CPP_CHECKS.items()},
    "PY3": "print(sum(map(int,input().split())))",
    "C11": '#include <stdio.h>\nint main(void){long long a,b;if(scanf("%lld%lld",&a,&b)==2)printf("%lld",a+b);}',
    "JAVA": """import java.util.*;
public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.println(sc.nextLong() + sc.nextLong());
    }
}""",
    "RUST": """fn main() {
    let mut s = String::new();
    std::io::stdin().read_line(&mut s).unwrap();
    println!("{}", s.split_whitespace().map(|v| v.parse::<i64>().unwrap()).sum::<i64>());
}""",
    "PAS": "program Sum; var a,b:int64; begin readln(a,b); writeln(a+b); end.",
}


def check(grade, lang, source, *, memory=32, expected="3000000001\n", preview=False):
    manifest = {"profile": PROFILE, "seconds": 1, "memory": memory,
                "tests": [{"input": "3000000000 1\n", "output": "" if preview else expected, "weight": 1}]}
    manifest["checksum"] = digest(manifest)
    job = {"id": 1, "language": lang, "source": source, "manifest": manifest, "preview": preview}
    attempt = Attempt(1, (1,))
    output = ""
    # One tiny test and a bounded compiler log fit in the socket buffer.
    reader, writer = socket.socketpair()
    with reader, writer:
        start = monotonic()
        grade(writer, job)
        while not attempt.finished:
            event = receive_packet(reader, monotonic() + 2)
            attempt.accept(event)
            if event["name"] == "compile-error":
                output = event.get("log", "")
            if preview and event["name"] == "test-case-status":
                output = event["cases"][0]["output"]
    result = attempt.summary()
    print(lang, result, "wall=%.2fs" % (monotonic() - start), output[:500], flush=True)
    return result["verdict"], output


def available(grade, runtimes):
    ready = []
    for lang in runtimes:
        try:
            verdict, _ = check(grade, lang, SOURCES[lang])
            if verdict == "AC":
                ready.append(lang)
            else:
                logging.error("%s unavailable: %s", lang, verdict)
        except Exception:
            logging.exception("%s failed its startup check", lang)
    return ready
