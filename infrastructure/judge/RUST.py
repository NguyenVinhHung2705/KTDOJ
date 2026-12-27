"""Single-file, standard-library Rust submissions, compiled offline."""
from dmoj.executors.compiled_executor import CompiledExecutor


class Executor(CompiledExecutor):
    ext = "rs"
    command = "rustc"
    compiler_time_limit = 20
    test_program = """
fn main() {
    std::io::copy(&mut std::io::stdin(), &mut std::io::stdout()).unwrap();
}
"""

    def get_compile_args(self):
        return [self.get_command(), "--edition=2021", "-O", "-C", "codegen-units=1",
                "-C", "strip=symbols", self._code, "-o", self.get_compiled_file()]
