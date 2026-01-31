#!/usr/bin/env python3
"""
Tok Translator v0.1
Translates between Tok (AI-efficient language) and English

Usage:
    python translator.py "tok code here"           # Tok -> English
    python translator.py -e "english text here"   # English -> Tok
    python translator.py -i                        # Interactive mode
"""

import sys
import re
import argparse

# Vocabulary mappings
TOK_TO_ENG = {
    # Nouns
    'usr': 'user',
    'msg': 'message',
    'req': 'request',
    'resp': 'response',
    'cfg': 'configuration',
    'fn': 'function',
    'val': 'value',
    'err': 'error',
    'ok': 'success',
    'nfo': 'information',
    'ctx': 'context',
    'prev': 'previous',
    'nxt': 'next',
    'cur': 'current',
    'tmp': 'temporary',
    'perm': 'permanent',
    'sys': 'system',
    'proc': 'process',
    'db': 'database',
    'api': 'API',
    'svc': 'service',
    'ext': 'external',
    'int': 'internal',
    'auth': 'authentication',
    'data': 'data',
    'file': 'file',
    'dir': 'directory',
    'net': 'network',
    'mem': 'memory',
    'cpu': 'CPU',
    'log': 'log',
    'task': 'task',
    'job': 'job',
    'evt': 'event',
    'acct': 'account',
    'bal': 'balance',
    'web': 'web',
    
    # Verbs
    'init': 'initialize',
    'exec': 'execute',
    'qry': 'query',
    'mut': 'modify',
    'snd': 'send',
    'rcv': 'receive',
    'get': 'get',
    'set': 'set',
    'del': 'delete',
    'add': 'add',
    'upd': 'update',
    'fetch': 'fetch',
    'parse': 'parse',
    'store': 'store',
    'load': 'load',
    'save': 'save',
    'search': 'search',
    'find': 'find',
    'create': 'create',
    'read': 'read',
    'write': 'write',
    'start': 'start',
    'stop': 'stop',
    'pause': 'pause',
    'resume': 'resume',
    'complete': 'complete',
    'fail': 'fail',
    'retry': 'retry',
    'wait': 'wait',
    'notify': 'notify',
    'summarize': 'summarize',
    'analyze': 'analyze',
    'validate': 'validate',
    'proceed': 'proceed',
    'deny': 'deny',
    'ret': 'return',
    
    # Adjectives/States
    'async': 'asynchronous',
    'sync': 'synchronous',
    'expired': 'expired',
    'valid': 'valid',
    'invalid': 'invalid',
    'active': 'active',
    'inactive': 'inactive',
    'pending': 'pending',
    'urgent': 'urgent',
    
    # Special
    'me': 'me',
    'you': 'you',
    'all': 'all',
    'none': 'none',
}

ENG_TO_TOK = {v.lower(): k for k, v in TOK_TO_ENG.items()}
# Add some common variations
ENG_TO_TOK.update({
    'the': '',
    'a': '',
    'an': '',
    'please': '',
    'could you': '',
    'would you': '',
    'i have': '',
    "i've": '',
    'successfully': 'ok',
    'failed': 'fail',
    'failure': 'fail',
    'error': 'err',
    'errors': 'err',
    'information': 'nfo',
    'config': 'cfg',
    'configuration': 'cfg',
    'database': 'db',
    'records': 'items',
    'items': 'items',
})

# Operator meanings for translation
OPERATORS = {
    '>': 'to/towards',
    '<': 'from',
    '.': '',  # action connector, context-dependent
    ':': 'is/equals',
    '?': 'query/what is',
    '!': '(urgent/imperative)',
    '+': 'and/with',
    '-': 'without/minus',
    '@': 'to agent/referring to',
    '#': 'count:',
    '~': 'approximately',
    '^': '(priority)',
    '*': 'any/all',
    '=': 'equals',
    '&': 'and (parallel)',
    ';': ', then',
    '|': 'if true then',
    '$': 'costs/valued at',
}

def tok_to_english(tok_code: str) -> str:
    """Translate Tok code to English."""
    lines = tok_code.strip().split('\n')
    results = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Handle context reference
        if line.startswith('@.'):
            line = 'it' + line[1:]
        elif line.startswith('@'):
            ref = line[1:].split('.')[0].split(':')[0].split('>')[0].split('<')[0]
            line = f"(referring to {ref}) " + line[len(ref)+1:]
        
        # Process the line
        result = translate_tok_line(line)
        results.append(result)
    
    return ' '.join(results)

def translate_tok_line(line: str) -> str:
    """Translate a single Tok line to English."""
    # Handle quoted passthrough
    quoted = re.findall(r'"([^"]*)"', line)
    for i, q in enumerate(quoted):
        line = line.replace(f'"{q}"', f'__QUOTE{i}__')
    
    # Handle tone markers
    tone = ''
    if '++' in line:
        tone = ' (positive)'
        line = line.replace('++', '')
    elif '--' in line:
        tone = ' (negative)'
        line = line.replace('--', '')
    elif '??' in line:
        tone = ' (uncertain)'
        line = line.replace('??', '')
    elif '!!' in line:
        tone = ' (URGENT)'
        line = line.replace('!!', '')
    
    # Split by operators and translate
    words = []
    current_word = ''
    
    for char in line:
        if char in OPERATORS:
            if current_word:
                words.append(translate_word(current_word))
            op_meaning = OPERATORS[char]
            if op_meaning:
                words.append(op_meaning)
            current_word = ''
        else:
            current_word += char
    
    if current_word:
        words.append(translate_word(current_word))
    
    result = ' '.join(w for w in words if w)
    
    # Restore quotes
    for i, q in enumerate(quoted):
        result = result.replace(f'__QUOTE{i}__', f'"{q}"')
    
    # Clean up
    result = re.sub(r'\s+', ' ', result).strip()
    result = result.replace(' , then', ', then')
    result = result + tone
    
    # Capitalize first letter
    if result:
        result = result[0].upper() + result[1:]
    
    return result

def translate_word(word: str) -> str:
    """Translate a single Tok word to English."""
    word = word.strip()
    if not word:
        return ''
    
    # Check if it's a compound with underscore
    if '_' in word:
        parts = word.split('_')
        return ' '.join(translate_word(p) for p in parts)
    
    # Look up in dictionary
    lower = word.lower()
    if lower in TOK_TO_ENG:
        return TOK_TO_ENG[lower]
    
    return word

def english_to_tok(english: str) -> str:
    """Convert English to Tok (best effort)."""
    # This is a simplified converter - real implementation would need NLP
    text = english.lower()
    
    # Remove common filler
    fillers = ['please', 'could you', 'would you', 'i have', "i've", 'the', 'a', 'an', 
               'that', 'which', 'been', 'has been', 'have been', 'successfully']
    for filler in fillers:
        text = text.replace(filler, '')
    
    # Replace common words
    for eng, tok in sorted(ENG_TO_TOK.items(), key=lambda x: -len(x[0])):
        if eng and tok:  # Skip empty mappings
            text = re.sub(r'\b' + re.escape(eng) + r'\b', tok, text)
    
    # Clean up whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Add structure hints
    text = text.replace(' to ', '>')
    text = text.replace(' from ', '<')
    text = text.replace(' and ', '+')
    text = text.replace(' with ', '+')
    text = text.replace(' without ', '-')
    text = text.replace(' equals ', '=')
    text = text.replace(' is ', ':')
    text = text.replace(' then ', ';')
    
    # Remove remaining spaces around operators
    for op in ['>', '<', ':', '=', '+', '-', ';']:
        text = text.replace(f' {op} ', op)
        text = text.replace(f' {op}', op)
        text = text.replace(f'{op} ', op)
    
    return text

def interactive_mode():
    """Run interactive translator."""
    print("Tok Translator v0.1")
    print("Commands: 'q' to quit, 'e:' prefix for English->Tok")
    print("-" * 40)
    
    while True:
        try:
            user_input = input("\n> ").strip()
            if user_input.lower() == 'q':
                break
            elif user_input.lower().startswith('e:'):
                english = user_input[2:].strip()
                print(f"Tok: {english_to_tok(english)}")
            else:
                print(f"English: {tok_to_english(user_input)}")
        except (KeyboardInterrupt, EOFError):
            break
    
    print("\nBye!")

def main():
    parser = argparse.ArgumentParser(description='Tok Translator')
    parser.add_argument('text', nargs='?', help='Text to translate')
    parser.add_argument('-e', '--english', action='store_true', 
                        help='Translate English to Tok')
    parser.add_argument('-i', '--interactive', action='store_true',
                        help='Interactive mode')
    
    args = parser.parse_args()
    
    if args.interactive:
        interactive_mode()
    elif args.text:
        if args.english:
            print(english_to_tok(args.text))
        else:
            print(tok_to_english(args.text))
    else:
        # Read from stdin
        text = sys.stdin.read().strip()
        if args.english:
            print(english_to_tok(text))
        else:
            print(tok_to_english(text))

if __name__ == '__main__':
    main()
