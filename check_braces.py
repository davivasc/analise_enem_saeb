def check_latex_syntax(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Check curly braces
    open_braces = 0
    close_braces = 0
    line_num = 1
    brace_stack = []

    for char_idx, char in enumerate(content):
        if char == '\n':
            line_num += 1
        elif char == '{':
            open_braces += 1
            brace_stack.append(line_num)
        elif char == '}':
            close_braces += 1
            if brace_stack:
                brace_stack.pop()
            else:
                print(f"Extra closing brace '}}' at line {line_num}")
                
    if brace_stack:
        print(f"Mismatched open braces '{'{'}'. Unclosed braces started at lines: {brace_stack}")
    else:
        print(f"Curly braces are balanced ({open_braces} open, {close_braces} close).")

    # 2. Check \begin and \end environments
    begins = re.findall(r'\\begin\{([a-zA-Z0-9\*]+)\}', content)
    ends = re.findall(r'\\end\{([a-zA-Z0-9\*]+)\}', content)
    
    print(f"Found {len(begins)} \\begin declarations and {len(ends)} \\end declarations.")
    
    env_stack = []
    lines = content.split('\n')
    for idx, line in enumerate(lines):
        line_no = idx + 1
        # Find all begins in the line
        for match in re.finditer(r'\\begin\{([a-zA-Z0-9\*]+)\}', line):
            env_stack.append((match.group(1), line_no))
        # Find all ends in the line
        for match in re.finditer(r'\\end\{([a-zA-Z0-9\*]+)\}', line):
            env_name = match.group(1)
            if not env_stack:
                print(f"Found \\end{{{env_name}}} at line {line_no} but environment stack is empty!")
            else:
                top_env, start_line = env_stack.pop()
                if top_env != env_name:
                    print(f"Mismatched environment: opened \\begin{{{top_env}}} at line {start_line}, but closed with \\end{{{env_name}}} at line {line_no}")

    if env_stack:
        print(f"Unclosed environments: {env_stack}")
    else:
        print("All \\begin and \\end environments are balanced.")

import re
if __name__ == '__main__':
    check_latex_syntax('tcc_unb.tex')
