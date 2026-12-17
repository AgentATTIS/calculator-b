from language import Number, Variable, Unary, Binary, Call

tree = Binary(op='+', left=Call(name='sin', argument=Variable(name='x')), right=Binary(op='^', left=Variable(name='y'), right=Number(value=2.0)))
