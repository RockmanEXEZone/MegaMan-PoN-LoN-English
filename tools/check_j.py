import ast
import builtins
import re
import struct
from argparse import ArgumentParser
from collections.abc import Iterable
from io import BytesIO
from pathlib import Path
from dataclasses import dataclass, field

arg_parser = ArgumentParser()
arg_parser.add_argument("j_in", type=Path)
args = arg_parser.parse_args()
path_j_in: Path = args.j_in

@dataclass
class StackMapEntry:
	tag: int
	index: int|None = None

@dataclass
class Type:
	primitive: str
	obj_name: str = None
	ref_type: Type = None

	@staticmethod
	def common_locals(a: list[Type], b: list[Type]) -> list[Type]:
		print(f"MERGING {a} and {b}")
		c: list[Type] = []
		for i in range(min(len(a), len(b))):
			if a[i] == b[i]:
				c.append(a[i])
				continue

			# one is initialized and other is not; keep uninitialized
			elif a[i] is None or b[i] is None:
				ci = None

			# different types of object; merge into non-null reference (generic object reference)
			elif (a[i].primitive == "array" and b[i].primitive == "object") or \
				(b[i].primitive == "array" and a[i].primitive == "object") or \
				(a[i].primitive == "object" and b[i].primitive == "object" and a[i].obj_name != b[i].obj_name):
				ci = Type("object", obj_name="java/lang/Object")

			# one is null and the other is not; keep the non-null local
			elif a[i].primitive == "null" and b[i].primitive in ["object", "array"]:
				ci = b[i]
			elif b[i].primitive == "null" and a[i].primitive in ["object", "array"]:
				ci = a[i]

			# incompatible primitives; change to bogus
			else:
				print(f"{"":4}CANNOT MERGE {a[i]} and {b[i]}")
				ci = None
			
			print(f"{"":4}{a[i]} and {b[i]} -> {ci}")
			c.append(ci)

		# trim bogus at the end
		while c and c[-1] is None:
			c = c[:-1]
		
		return c

	def expect(self, type: str|Type|Iterable[str]|Iterable[Type]) -> Type:
		if isinstance(type, str) or not isinstance(type, Iterable):
			type = [type]
		if isinstance(type[0], str):
			type = [Type(t) for t in type]

		assert any(self.is_subtype_of(super) for super in type), f"expected {" or ".join([repr(t) for t in type])}; got {self}"
		return self

	def expect_array_of(self, type: str|Type|Iterable[str]|Iterable[Type]) -> Type:
		if isinstance(type, str) or not isinstance(type, Iterable):
			type = [type]

		if isinstance(type[0], str):
			assert self.primitive == "array" and self.ref_type.primitive in type, f"expected {" or ".join([t + "[]" for t in type])}; got {self.primitive}"
		elif isinstance(type[0], Type):
			assert self.primitive == "array" and any(self.ref_type.is_subtype_of(super) for super in type), f"expected {" or ".join([repr(t) + "[]" for t in type])}; got {self}"
		else:
			assert False
		return self

	def expect_reference(self) -> Type:
		assert self.is_reference(), f"expected reference; got {self}"
		return self

	def expect_reference_array(self) -> Type:
		assert self.primitive == "array" and self.ref_type.is_reference(), f"expected reference array; got {self}"
		return self

	def is_category1(self) -> bool:
		return not self.is_category2()

	def is_category2(self) -> bool:
		return self.primitive in ["long", "double"]

	def is_reference(self) -> bool:
		return self.primitive in ["array", "object", "null"]

	def widen(self) -> Type:
		match self.primitive:
			case "boolean" | "byte" | "char" | "short":
				return Type("int")
			case _:
				return self

	def is_subtype_of(self, super: Type) -> bool:
		match self.primitive:
			case "null":
				return super.primitive in ["object", "array"]
			case "object":
				return (super.primitive == "object") # TODO: actually check inheritance
			case "array":
				return (super.primitive == "array" and (super.ref_type is None or self.ref_type.is_subtype_of(super.ref_type)))
			case "boolean":
				return super.primitive in ["boolean", "byte", "char", "short", "int", "long", "float", "double"]
			case "byte":
				return super.primitive in ["byte", "char", "short", "int", "long", "float", "double"]
			case "char":
				return super.primitive in ["char", "int", "long", "float", "double"]
			case "short":
				return super.primitive in ["short", "int", "long", "float", "double"]
			case "int":
				return super.primitive in ["int", "long", "float", "double"]
			case "long":
				return super.primitive in ["long", "float", "double"]
			case "float":
				return super.primitive in ["float", "double"]
			case _:
				return super.primitive == self.primitive

	def to_stack_map_entry(self) -> StackMapEntry:
		match self.primitive:
			case "boolean" | "byte" | "char" | "short" | "int":
				return StackMapEntry(1)
			case "float":
				return StackMapEntry(2)
			case "double":
				return StackMapEntry(3)
			case "long":
				return StackMapEntry(4)
			case "null":
				return StackMapEntry(5)
			case "object" | "array":
				return StackMapEntry(7)
			case "pad": # does not appear in stackmap
				return None
			case _:
				raise builtins.Exception(f"cannot map primitive {self.primitive}")

	def to_primitives(self) -> str:
		match self.primitive:
			case "boolean":
				return "Z"
			case "byte":
				return "B"
			case "char":
				return "C"
			case "short":
				return "S"
			case "int":
				return "I"
			case "long":
				return "J"
			case "float":
				return "F"
			case "double":
				return "D"
			case "object":
				return "L" + self.obj_name + ";"
			case "array":
				return "[" + self.ref_type.to_primitives()
			
	@staticmethod
	def from_primitives(primitive: str) -> tuple[int, Type|None]:
		match primitive[0]:
			case "[":
				ref_type = Type.from_primitives(primitive[1:])
				return (1 + ref_type[0], Type("array", ref_type=ref_type[1]))
			case "V":
				return (1, None)
			case "Z":
				return (1, Type("boolean"))
			case "B":
				return (1, Type("byte"))
			case "C":
				return (1, Type("char"))
			case "S":
				return (1, Type("short"))
			case "I":
				return (1, Type("int"))
			case "J":
				return (1, Type("long"))
			case "F":
				return (1, Type("float"))
			case "D":
				return (1, Type("double"))
			case "L":
				obj_end = primitive.index(";")
				return (1 + obj_end, Type("object", obj_name=primitive[1:obj_end]))
			case _:
				return len(primitive), Type("object", obj_name=primitive)

	def __repr__(self) -> str:
		match self.primitive:
			case "object":
				return self.obj_name
			case "array":
				return repr(self.ref_type) + "[]"
			case _:
				return self.primitive

@dataclass
class Attribute:
	type: str
	value: str

@dataclass
class StackFrame:
	stack: list[Type]
	locals: list[Type]

@dataclass
class Exception:
	ex_type: str
	try_start_label: str
	try_end_label: str
	catch_label: str

@dataclass
class Goto:
	frame: StackFrame
	depth: int
	reload_frame: bool = field(repr=False)

@dataclass
class Code:
	declared_stack: int
	declared_locals: int
	max_stack: int = field(default=0, repr=False)
	max_locals: int = field(default=0, repr=False)

	current_depth: int = 0
	reachable: bool = True

	offset: int = field(default=0, repr=False)
	stack: list[Type] = field(default_factory=list)
	locals: list[Type] = field(default_factory=list)
	exceptions: list[Exception] = field(default_factory=list, repr=False)
	labels: dict[str, int] = field(default_factory=dict, repr=False)
	gotos: dict[str, Goto] = field(default_factory=dict, repr=False)
	stackframes: dict[int, StackFrame] = field(default_factory=dict, repr=False)
	
	stackmap: bytes|None = field(default=None, repr=False)

	def copy_stackframe(self) -> StackFrame:
		return StackFrame(self.stack.copy(), self.locals.copy())

	def add_goto(self, label: str, frame: StackFrame, depth: int, reload_frame: bool = True) -> None:
		goto: Goto
		if label in self.gotos:
			goto = self.gotos[label]
			if not goto.reload_frame and reload_frame:
				locals = frame.locals.copy()
				print(f"overwriting frame of non-reload goto {label}: {goto.frame} -> {frame}")
				goto.frame.stack = frame.stack.copy()
			elif goto.reload_frame and reload_frame:
				assert str(goto.frame.stack) == str(frame.stack), f"misaligned stack"
				locals = Type.common_locals(goto.frame.locals, frame.locals)
				print(f"update existing goto {label}: {goto.frame.locals} -> {locals}")
			else:
				locals = goto.frame.locals
			if depth < goto.depth:
				print(f"update existing goto {label}: depth {goto.depth} -> {depth}")
				depth = goto.depth
			goto.frame.locals = locals
			if reload_frame: # reload frame if at least one source causes a reload
				goto.reload_frame = True
		else:
			goto = Goto(frame, depth, reload_frame)
			print(f"create goto {label} depth {depth}: {goto}")
		self.gotos[label] = goto

	def push_stack(self, type: Type) -> None:
		self.stack.append(type)
		self.max_stack = max(self.max_stack, sum(2 if v is not None and v.is_category2() else 1 for v in self.stack))

	def pop_stack(self) -> Type:
		assert len(self.stack) > 0, "tried to pop from empty stack"
		return self.stack.pop()

	def store_local(self, i: int, type: Type):
		if type.primitive == "object" and type.obj_name is None:
			raise builtins.Exception()
		if type is None:
			raise builtins.Exception()

		new_len = max(len(self.locals), i + (2 if type.is_category2() else 1))
		while len(self.locals) < new_len:
			self.locals.append(None)
		
		self.locals[i] = type
		if type.is_category2():
			self.locals[i+1] = Type("pad")
		
		self.max_locals = max(self.max_locals, new_len)

	def load_local(self, i: int) -> Type:
		assert i < len(self.locals), f"unknown local {i}"
		assert self.locals[i] is not None, f"uninitialized local {i}"
		return self.locals[i]

	def build_stackmap(self, consts: list[list[str]]) -> bytes|None:
		offsets: set[int] = set()
		for goto in self.gotos:
			if not self.gotos[goto].reload_frame:
				continue
			assert goto.isdigit() or goto in self.labels, f"undefined label {goto}"
			offset = int(goto) if goto.isdigit() else self.labels[goto]
			assert offset in self.stackframes, f"missing stack from for offset {offset}"
			offsets.add(offset)
		offsets_sorted = list(offsets)
		offsets_sorted.sort()

		out = BytesIO()

		if len(offsets_sorted) > 0:
			out.write(struct.pack(">h", len(offsets_sorted)))
			for offset in offsets_sorted:
				out.write(struct.pack(">h", offset))
				frame = self.stackframes[offset]
				print(offset, frame)

				for x in ["locals", "stack"]:
					# get count without discarded entries
					out.write(struct.pack(">h", sum(1 for y in getattr(frame, x) if y is None or y.to_stack_map_entry())))
					var: Type
					for var in getattr(frame, x):
						entry: StackMapEntry
						if var is None:
							entry = StackMapEntry(0)
						else:
							entry = var.to_stack_map_entry()
						if entry is None:
							continue
						out.write(struct.pack(">b", entry.tag))
						if var is not None and var.primitive in ["object", "array"]:
							class_name = var.obj_name if var.primitive == "object" else var.to_primitives()
							try:
								entry.index = next(i for i in range(1, len(consts)) if consts[i] is not None and consts[i][0] == "Class" and consts[i][1] == class_name)
							except StopIteration:
								assert False, f"Class {class_name} not found in consts"
							out.write(struct.pack(">h", entry.index))
						print("\t", x[0], "\t", entry, var)
		
			return out.getvalue()
		else:
			return None


@dataclass
class Method:
	name: str
	access: str
	self_type: Type
	signature: str
	code: Code|None = field(default=None, repr=False)

	def return_type(self) -> Type|None:
		i = self.signature.index(")")
		return Type.from_primitives(self.signature[i+1:])[1]

	def args(self) -> list[Type]:
		assert self.signature[0] == "(", f"method signature does not start with ("
		
		args = []
		if self.self_type:
			args.append(self.self_type)

		i = 1
		while self.signature[i] != ")":
			t = Type.from_primitives(self.signature[i:])
			i += t[0]
			args.append(t[1])
		
		return args

@dataclass
class Class:
	name: str
	access: str
	super: bool|str|None
	method: Method|None = field(default=None, repr=False)

@dataclass
class J:
	consts: list[list[str]] = field(default_factory=list)
	c: Class = None

	@staticmethod
	def const_to_type(const: list[str]) -> Type:
		# used by ldc and ldc_w
		match const[0]:
			case "Int":
				return Type("int")
			case "Float":
				return Type("float")
			case "String":
				return Type("object", obj_name="java/lang/String")
			case "Class":
				return Type("object", obj_name="java/lang/Class")
			case _:
				assert False, f"unknown const type {const[0]}"

	@staticmethod
	def const2_to_type(const: list[str]) -> Type:
		# used by ldc2_w
		match const[0]:
			case "Long":
				return Type("long")
			case "Double":
				return Type("double")
			case _:
				assert False, f"unknown const2 type {const[0]}"

	def parse_line(self, l: str) -> None:
		l = l.strip()
		if len(l) == 0: return

		print("--------------------------------")
		if self.parse_class(l): return
		elif self.parse_super(l): return
		elif self.parse_method(l): return
		elif self.parse_end(l): return
		elif self.parse_attribute(l): return
		elif self.parse_catch(l): return
		elif self.parse_instruction(l): return

	# .class
	def parse_class(self, l: str) -> bool:
		m = re.match(r"\s*\.class(\s+(?P<access>public|private))?(\s+(?P<super>super))?\s+\[(?P<name>\d+)\]", l)
		if m:
			name: str = consts[int(m["name"])][1]
			access: str = m["access"] or "private"
			has_super: bool|None = True if m["super"] else None
			self.c = Class(name, access, has_super)
			if not has_super: print (self.c)
			return True
		return False

	# .super
	def parse_super(self, l: str) -> bool:
		m = re.match(r"\s*\.super\s+\[(?P<name>\d+)\]", l)
		if m:
			assert self.c is not None, ".super not in .class"
			assert self.c.super == True, ".super already declared"
			name: str = consts[int(m["name"])][1]
			self.c.super = name
			print (self.c)
			return True
		return False

	# .method
	def parse_method(self, l: str) -> bool:
		m = re.match(r"\s*\.method(\s+(?P<access>public|private))?(\s+(?P<static>static))?\s+\[(?P<name>\d+)\]\s+:\s+\[(?P<signature>\d+)\]", l)
		if m:
			assert self.c is not None, ".method not in .class"
			assert self.c.method is None, ".method already declared"
			access: str = m["access"] or "private"
			static: bool = True if m["static"] else False
			name: str = consts[int(m["name"])][1]
			signature: str = consts[int(m["signature"])][1]
			self.c.method = Method(name, access, None if static else Type("object", self.c.name), signature)
			print(".method", self.c.method)
			return True
		return False

	# .end
	def parse_end(self, l: str) -> bool:
		m = re.match(r"\s*\.end\s+(?P<type>\w+)", l)
		if m:
			type: str = m["type"]
			match type:
				case "class":
					assert self.c is not None, ".end class without .class"
					assert self.c.super != True, ".super missing"
				case "method":
					assert self.c is not None, ".end method outside of .class"
					assert self.c.method is not None, ".end method without .method"
					print(".end method", self.c.method.name)
					print()
					self.c.method = None
				case "code":
					assert self.c is not None, ".end code outside of .class"
					assert self.c.method is not None, ".end code outside of .method"
					assert self.c.method.code is not None, ".end code without .code"
					print(".end code", self.c.method.code)

					assert self.c.method.code.declared_stack == self.c.method.code.max_stack, f".code stack declared {self.c.method.code.declared_stack}, actual {self.c.method.code.max_stack}"
					assert self.c.method.code.declared_locals == self.c.method.code.max_locals, f".code locals declared {self.c.method.code.declared_locals}, actual {self.c.method.code.max_locals}"
					assert len(self.c.method.code.stack) == 0, "stack not empty"

					if self.c.method.code.stackmap is None:
						stackmap: bytes = self.c.method.code.build_stackmap(self.consts)
						if stackmap is not None:
							assert False, f"missing stackmap: expected {stackmap}"

					self.c.method.code = None
			return True
		return False

	# .attribute
	def parse_attribute(self, l: str) -> bool:
		m = re.match(r"\s*\.attribute \[(?P<type>\d+)\]\s+(?P<value>[^\r\n]+)", l)
		if m:
			type: str = consts[int(m["type"])][1]
			value: str = m["value"]
			attr = Attribute(type, value)
			print(".attribute", attr)
			match attr.type:
				case "Code":
					x = attr.value.split(" ")
					stack: int = None
					locals: int = None
					assert x[0] == ".code", ".attribute Code without .code"
					i = 1
					while i < len(x):
						if x[i] == "stack":
							assert stack is None, "stack size already declared"
							stack = int(x[i+1])
							i = i + 2
							continue
						elif x[i] == "locals":
							assert locals is None, "locals size already declared"
							locals = int(x[i+1])
							i = i + 2
							continue
						else:
							assert False, f"unknown keyword {x[i]}"
					assert stack is not None, "stack size declaration missing"
					assert locals is not None, "locals size declaration missing"
					assert self.c.method is not None, ".code outside of .method"
					assert self.c.method.code is None, ".code inside .code"
					self.c.method.code = Code(stack, locals)

					i = 0
					args = self.c.method.args()
					for a in args:
						self.c.method.code.store_local(i, a)
						i += 2 if a.is_category2() else 1

					print(".code", self.c.method.code)

				case "StackMap":
					assert self.c.method is not None, "StackMap outside of .method"
					assert self.c.method.code is not None, "StackMap without .code"
					exp_stackmap: bytes = self.c.method.code.build_stackmap(self.consts)
					got_stackmap: bytes = ast.literal_eval(value)

					self.c.method.code.stackmap = exp_stackmap

					assert exp_stackmap == got_stackmap, f"incorrect stackmap: expected {exp_stackmap}; got {got_stackmap}"
					print("\t", "StackMap OK!")
			
			return True
		return False

	# .catch
	def parse_catch(self, l: str) -> bool:
		m = re.match(r"\s*\.catch\s+\[(?P<type>\d+)\]\s+from\s+(?P<try_start>\w+)\s+to\s+(?P<try_end>\w+)\s+using\s+(?P<catch>\w+)", l)
		if m:
			type: str = consts[int(m["type"])][1]
			try_start: str = m["try_start"]
			try_end: str = m["try_end"]
			catch: str = m["catch"]

			assert self.c is not None, ".catch outside of .class"
			assert self.c.method is not None, ".catch outside of .method"
			assert self.c.method.code is not None, ".catch outside of .code"
			print(f"start catch with locals {self.c.method.code.locals}")
			self.c.method.code.add_goto(try_start, self.c.method.code.copy_stackframe(), self.c.method.code.current_depth + 1, reload_frame=False)
			self.c.method.code.add_goto(try_end, self.c.method.code.copy_stackframe(), self.c.method.code.current_depth, reload_frame=False)
			self.c.method.code.push_stack(Type("object", obj_name=type))
			self.c.method.code.add_goto(catch, self.c.method.code.copy_stackframe(), self.c.method.code.current_depth + 1)
			self.c.method.code.pop_stack()
			self.c.method.code.exceptions.append(Exception(type, try_start, try_end, catch))

			# not sure why but sometimes Krakatau emits the .catch AFTER the try-start label...
			if try_start in self.c.method.code.labels:
				print(f"already passed try-start {try_start}")
				offset = self.c.method.code.labels[try_start]
				if str(self.c.method.code.stackframes[offset]) != str(self.c.method.code.gotos[catch].frame.locals):
					locals = self.c.method.code.stackframes[offset].locals.copy()
					print(f"passed post-declared try-start {try_start}: update catch locals: {self.c.method.code.gotos[catch].frame.locals} -> {locals}")
					self.c.method.code.gotos[catch].frame.locals = locals
				else:
					print(f"passed post-declared try-start {try_start}: no update needed: {self.c.method.code.stackframes[offset]}")
			return True
		return False

	def parse_instruction(self, l: str) -> bool:
		# Matches label and/or instruction
		m = re.match(r"\s*((?P<label>\w+):)?\s*(?!\.)(?P<instr>[^\r\n\s\.:]+)?(\s+(?P<args>[^\r\n:]+))?", l)
		if m:
			label: str|None = m["label"]
			instr: str|None = m["instr"]
			args: list[str] = (m["args"] or "").split(" ")
			
			assert self.c is not None, "instruction outside of .class"
			assert self.c.method is not None, "instruction outside of .method"
			assert self.c.method.code is not None, "instruction outside of .code"

			offset = self.c.method.code.offset
			ex_try_start: Exception|None = None
			ex_try_end: Exception|None = None
			ex_catch: Exception|None = None
			goto: Goto|None = None
			frame: StackFrame|None = None
			reachable: bool = self.c.method.code.reachable

			if label:
				assert label not in self.c.method.code.labels, f"duplicate label {label}"
				self.c.method.code.labels[label] = offset

				# check if we are at the start of a try-block
				try:
					ex_try_start = next(e for e in self.c.method.code.exceptions if e.try_start_label == label)
					print(f"start try {ex_try_start.try_start_label}-{ex_try_start.try_end_label}")
				except StopIteration:
					pass

				# check if we are at the end of a try-block
				try:
					ex_try_end = next(e for e in self.c.method.code.exceptions if e.try_end_label == label)
					print(f"end try {ex_try_end.try_start_label}-{ex_try_end.try_end_label}")
				except StopIteration:
					pass

				# check if we are at the start of a catch-block
				try:
					ex_catch = next(e for e in self.c.method.code.exceptions if e.catch_label == label)
					print(f"catch", ex_catch.ex_type)
				except StopIteration:
					pass

				if label in self.c.method.code.gotos:
					goto = self.c.method.code.gotos[label]
					if goto.reload_frame:
						frame = self.c.method.code.gotos[label].frame

			if frame:
				print(f"load frame {label} with depth {goto.depth}:", frame)

				if not reachable:
					print("unreachable code; reload stack and locals from frame")
					self.c.method.code.stack = frame.stack.copy()
					self.c.method.code.locals = frame.locals.copy()
				else:
					# normal jump
					if goto.depth < self.c.method.code.current_depth:
						print(f"depth {self.c.method.code.current_depth} -> {goto.depth}: reload locals from frame")
						self.c.method.code.locals = Type.common_locals(self.c.method.code.locals, frame.locals)
						self.c.method.code.current_depth = goto.depth
					else:
						self.c.method.code.locals = Type.common_locals(self.c.method.code.locals, frame.locals)
				
				assert str(self.c.method.code.stack) == str(frame.stack), "misaligned stack"
				self.c.method.code.reachable = True # we are reachable again

				print("state is now:", self.c.method.code.stack, self.c.method.code.locals)

			if label:
				# if we reached the start of the try-block we need to copy the actual locals we ended up with to the catch of the try block
				if ex_try_start:
					if str(self.c.method.code.locals) != str(self.c.method.code.gotos[ex_try_start.catch_label].frame.locals):
						locals = self.c.method.code.locals.copy()
						print(f"reached pre-declared try-start {label}: update catch locals: {self.c.method.code.gotos[ex_try_start.catch_label].frame.locals} -> {locals}")
						self.c.method.code.gotos[ex_try_start.catch_label].frame.locals = locals
					else:
						print(f"reached pre-declared try-start {label}: no update needed: {self.c.method.code.locals}")

					# enter try block
					print(f"current depth {self.c.method.code.current_depth} -> {self.c.method.code.current_depth + 1}")
					self.c.method.code.current_depth += 1
					if goto: # we may get here from a previous goto, but our current depth is leading
						goto.depth = self.c.method.code.current_depth

				if ex_try_end:
					# exit try block
					print(f"current depth {self.c.method.code.current_depth} -> {self.c.method.code.current_depth - 1}")
					self.c.method.code.current_depth -= 1
				
				if goto and goto.reload_frame:
					# update existing goto with actual frame that we ended up with
					# don't do this for unreachables (e.g. else or catch blocks)
					# This works for some functions but not some others (which this breaks)...
					if reachable:
						if str(goto.frame.locals) != str(self.c.method.code.locals):
							locals = self.c.method.code.locals.copy()
							print(f"reached goto {label}: update locals {goto.frame.locals} -> {locals}")
							goto.frame.locals = locals
						else:
							print(f"reached goto {label}: no update needed: {goto.frame.locals}")
					if not reachable or goto.depth < self.c.method.code.current_depth:
						print(f"reached goto {label}: depth {self.c.method.code.current_depth} -> {goto.depth}")
						self.c.method.code.current_depth = goto.depth

			# Capture stack frame at offset
			if frame is None:
				frame = self.c.method.code.copy_stackframe()
			self.c.method.code.stackframes[self.c.method.code.offset] = frame

			expanded_args = []
			try:
				expanded_args = [str(consts[int(a[1:-1])]) for a in args if a and a.startswith("[") and a.endswith("]") and a[1:-1].isdecimal()]
			except:
				pass
			print(f"{label + ":" if label else "":8}{str(self.c.method.code.offset):8}{f"d={self.c.method.code.current_depth}":8}{instr if instr else ""} {" ".join(args) if args else ""}{" ; " + ", ".join(expanded_args) if expanded_args else ""}")
			stack = self.c.method.code.stack
			locals = self.c.method.code.locals
			depth: int = self.c.method.code.current_depth

			if instr is not None:
				assert self.c.method.code.reachable or instr == "nop", "unreachable code"

				if instr == "wide":
					instr = args[0]
					args = args[1:]
					if instr == "iinc":
						self.c.method.code.offset += 3 # extra wide instr + extra byte for index + extra byte for const
					elif instr in ["iload", "fload", "aload", "lload", "dload", "istore", "fstore", "astore", "lstore", "dstore", "ret"]:
						self.c.method.code.offset += 2 # extra wide instr + extra byte for index
					else:
						assert False, f"invalid wide instruction {instr}"

				match instr:
					case "aaload":
						index = self.c.method.code.pop_stack()
						arrayref = self.c.method.code.pop_stack()
						arrayref.expect_reference_array()
						index.expect("int")
						self.c.method.code.push_stack(arrayref.ref_type)
					case "aastore":
						value = self.c.method.code.pop_stack()
						index = self.c.method.code.pop_stack()
						arrayref = self.c.method.code.pop_stack()
						arrayref.expect_reference_array()
						index.expect("int")
						value.expect_reference()
					case "aconst_null":
						self.c.method.code.push_stack(Type("null"))
					case "aload":
						self.c.method.code.offset += 1
						objectref = self.c.method.code.load_local(int(args[0]))
						objectref.expect_reference()
						self.c.method.code.push_stack(objectref)
					case "aload_0" | "aload_1" | "aload_2" | "aload_3":
						objectref = self.c.method.code.load_local(int(instr[-1]))
						objectref.expect_reference()
						self.c.method.code.push_stack(objectref)
					case "anewarray":
						self.c.method.code.offset += 2
						count = self.c.method.code.pop_stack()
						count.expect("int")
						arrayref = Type("array", ref_type=Type.from_primitives(consts[int(args[0][1:-1])][1])[1])
						self.c.method.code.push_stack(arrayref)
					case "areturn":
						value = self.c.method.code.pop_stack()
						value.expect_reference()
						self.c.method.code.stack.clear()
						self.c.method.code.reachable = False
					case "arraylength":
						arrayref = self.c.method.code.pop_stack()
						arrayref.expect("array")
						self.c.method.code.push_stack(Type("int"))
					case "astore":
						self.c.method.code.offset += 1
						objectref = self.c.method.code.pop_stack()
						objectref.expect_reference()
						self.c.method.code.store_local(int(args[0]), objectref)
					case "astore_0" | "astore_1" | "astore_2" | "astore_3":
						objectref = self.c.method.code.pop_stack()
						objectref.expect_reference()
						self.c.method.code.store_local(int(instr[-1]), objectref)
					case "baload":
						index = self.c.method.code.pop_stack()
						arrayref = self.c.method.code.pop_stack()
						arrayref.expect_array_of(["byte", "boolean"])
						index.expect("int")
						self.c.method.code.push_stack(arrayref.ref_type)
					case "bastore":
						value = self.c.method.code.pop_stack()
						index = self.c.method.code.pop_stack()
						arrayref = self.c.method.code.pop_stack()
						arrayref.expect_array_of(["byte", "boolean"])
						index.expect("int")
						value.expect("int")
					case "bipush":
						self.c.method.code.offset += 1
						self.c.method.code.push_stack(Type("int"))
					case "checkcast":
						self.c.method.code.offset += 2
						objectref = self.c.method.code.pop_stack()
						objectref.expect_reference()
						self.c.method.code.push_stack(Type("object", obj_name=consts[int(args[0][1:-1])][1]))
					case "dup":
						value = self.c.method.code.pop_stack()
						self.c.method.code.push_stack(value)
						self.c.method.code.push_stack(value)
					case "dup_x1":
						value1 = self.c.method.code.pop_stack()
						value2 = self.c.method.code.pop_stack()
						self.c.method.code.push_stack(value1)
						self.c.method.code.push_stack(value2)
						self.c.method.code.push_stack(value1)
					case "dup_x2":
						value1 = self.c.method.code.pop_stack()
						value2 = self.c.method.code.pop_stack()
						if value1.is_category1() and value2.is_category2():
							# Form 2
							self.c.method.code.push_stack(value1)
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
						elif (value3 := self.c.method.code.pop_stack()) and \
							value1.is_category1() and value2.is_category1() and value3.is_category1():
							# Form 1
							self.c.method.code.push_stack(value1)
							self.c.method.code.push_stack(value3)
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
						else:
							assert False, "invalid combination of category 1 and category 2 operands"
					case "dup2":
						value1 = self.c.method.code.pop_stack()
						if value1.is_category2():
							# Form 2
							self.c.method.code.push_stack(value1)
							self.c.method.code.push_stack(value1)
						elif (value2 := self.c.method.code.pop_stack()) and \
							value1.is_category1() and value2.is_category1():
							# Form 1
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
						else:
							assert False, "invalid combination of category 1 and category 2 operands"
					case "dup2_x1":
						value1 = self.c.method.code.pop_stack()
						value2 = self.c.method.code.pop_stack()
						if value1.is_category2() and value2.is_category1():
							# Form 2
							self.c.method.code.push_stack(value1)
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
						elif (value3 := self.c.method.code.pop_stack()) and \
							value1.is_category1() and value2.is_category1() and value3.is_category1():
							# Form 1
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
							self.c.method.code.push_stack(value3)
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
						else:
							assert False, "invalid combination of category 1 and category 2 operands"
					case "dup2_x2":
						value1 = self.c.method.code.pop_stack()
						value2 = self.c.method.code.pop_stack()
						if value1.is_category2() and value2.is_category2():
							# Form 4
							self.c.method.code.push_stack(value1)
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
						elif (value3 := self.c.method.code.pop_stack()) and \
							value1.is_category1() and value2.is_category1() and value3.is_category2():
							# Form 3
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
							self.c.method.code.push_stack(value3)
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
						elif value1.is_category2() and value2.is_category1() and value3.is_category1():
							# Form 2
							self.c.method.code.push_stack(value1)
							self.c.method.code.push_stack(value3)
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
						elif (value4 := self.c.method.code.pop_stack()) and \
							value1.is_category1() and value2.is_category1() and value3.is_category1() and value4.is_category1():
							# Form 1
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
							self.c.method.code.push_stack(value4)
							self.c.method.code.push_stack(value3)
							self.c.method.code.push_stack(value2)
							self.c.method.code.push_stack(value1)
						else:
							assert False, "invalid combination of category 1 and category 2 operands"
					case "getfield":
						self.c.method.code.offset += 2
						object = self.c.method.code.pop_stack()
						object.expect(["object", "null"])
						value = Type.from_primitives(consts[int(args[0][1:-1])][3])[1]
						self.c.method.code.push_stack(value)
					case "getstatic":
						self.c.method.code.offset += 2
						value = Type.from_primitives(consts[int(args[0][1:-1])][3])[1]
						self.c.method.code.push_stack(value)
					case "goto":
						self.c.method.code.offset += 2
						self.c.method.code.add_goto(args[0], self.c.method.code.copy_stackframe(), self.c.method.code.current_depth)
						self.c.method.code.stack.clear()
						self.c.method.code.reachable = False
					case "i2b":
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.push_stack(Type("byte"))
					case "i2c":
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.push_stack(Type("char"))
					case "i2d":
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.push_stack(Type("double"))
					case "i2f":
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.push_stack(Type("float"))
					case "i2l":
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.push_stack(Type("long"))
					case "i2s":
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.push_stack(Type("short"))
					case "iadd" | "iand" | "idiv" | "imul" | "ior" | "irem" | "ishl" | "ishr" | "isub" | "iushr" | "ixor":
						value2 = self.c.method.code.pop_stack()
						value1 = self.c.method.code.pop_stack()
						value1.expect("int")
						value2.expect("int")
						self.c.method.code.push_stack(Type("int"))
					case "iaload":
						index = self.c.method.code.pop_stack()
						arrayref = self.c.method.code.pop_stack()
						arrayref.expect_array_of("int")
						index.expect("int")
						self.c.method.code.push_stack(arrayref.ref_type)
					case "iastore":
						value = self.c.method.code.pop_stack()
						index = self.c.method.code.pop_stack()
						arrayref = self.c.method.code.pop_stack()
						arrayref.expect_array_of("int")
						index.expect("int")
						value.expect("int")
					case "if_icmpeq" | "if_icmpge" | "if_icmpgt" | "if_icmple" | "if_icmplt" | "if_icmpne":
						self.c.method.code.offset += 2
						value2 = self.c.method.code.pop_stack()
						value1 = self.c.method.code.pop_stack()
						value1.expect("int")
						value2.expect("int")
						self.c.method.code.add_goto(args[0], self.c.method.code.copy_stackframe(), self.c.method.code.current_depth)
						if args[0] in self.c.method.code.labels:
							self.c.method.code.current_depth -= 1 # jump back, so decrease depth
						else:
							self.c.method.code.current_depth += 1 # jump forward, so increase depth
					case "ifeq" | "ifge" | "ifgt" | "ifle" | "iflt" | "ifne":
						self.c.method.code.offset += 2
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.add_goto(args[0], self.c.method.code.copy_stackframe(), self.c.method.code.current_depth)
						if args[0] in self.c.method.code.labels:
							self.c.method.code.current_depth -= 1 # jump back, so decrease depth
						else:
							self.c.method.code.current_depth += 1 # jump forward, so increase depth
					case "ifnonnull" | "ifnull":
						self.c.method.code.offset += 2
						value = self.c.method.code.pop_stack()
						value.expect_reference()
						self.c.method.code.add_goto(args[0], self.c.method.code.copy_stackframe(), self.c.method.code.current_depth)
						if args[0] in self.c.method.code.labels:
							self.c.method.code.current_depth -= 1 # jump back, so decrease depth
						else:
							self.c.method.code.current_depth += 1 # jump forward, so increase depth
					case "iconst_m1" | "iconst_0" | "iconst_1" | "iconst_2" | "iconst_3" | "iconst_4" | "iconst_5":
						self.c.method.code.push_stack(Type("int"))
					case "iinc":
						self.c.method.code.offset += 2
						index = int(args[0])
						var = self.c.method.code.load_local(index)
						var.expect("int")
						self.c.method.code.store_local(index, var)
					case "iload":
						self.c.method.code.offset += 1
						value = self.c.method.code.load_local(int(args[0]))
						value.expect("int")
						self.c.method.code.push_stack(value)
					case "iload_0" | "iload_1" | "iload_2" | "iload_3":
						value = self.c.method.code.load_local(int(instr[-1]))
						value.expect("int")
						self.c.method.code.push_stack(value)
					case "ineg":
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.push_stack(Type("int"))
					case "invokedynamic" | "invokeinterface" | "invokespecial" | "invokestatic" | "invokevirtual":
						if instr in ["invokedynamic", "invokeinterface"]:
							self.c.method.code.offset += 4
						else:
							self.c.method.code.offset += 2
						method_meta = consts[int(args[0][1:-1])]
						method = Method(method_meta[2], "public", None if instr == "invokestatic" else Type("object", method_meta[1]), method_meta[3])
						method_args = method.args()
						method_return = method.return_type()
						for i in reversed(range(len(method_args))):
							a = self.c.method.code.pop_stack()
							a.expect(method_args[i].widen())
						if method_return is not None:
							self.c.method.code.push_stack(method_return)
					case "ireturn":
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.stack.clear()
						self.c.method.code.reachable = False
					case "istore":
						self.c.method.code.offset += 1
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.store_local(int(args[0]), value)
					case "istore_0" | "istore_1" | "istore_2" | "istore_3":
						value = self.c.method.code.pop_stack()
						value.expect("int")
						self.c.method.code.store_local(int(instr[-1]), value)
					case "l2d":
						value = self.c.method.code.pop_stack()
						value.expect("long")
						self.c.method.code.push_stack(Type("double"))
					case "l2f":
						value = self.c.method.code.pop_stack()
						value.expect("long")
						self.c.method.code.push_stack(Type("float"))
					case "l2i":
						value = self.c.method.code.pop_stack()
						value.expect("long")
						self.c.method.code.push_stack(Type("int"))
					case "ladd" | "land" | "ldiv" | "lmul" | "lor" | "lrem" | "lshl" | "lshr" | "lsub" | "lushr" | "lxor":
						value2 = self.c.method.code.pop_stack()
						value1 = self.c.method.code.pop_stack()
						value1.expect("long")
						value2.expect("long")
						self.c.method.code.push_stack(Type("long"))
					case "lcmp":
						value2 = self.c.method.code.pop_stack()
						value1 = self.c.method.code.pop_stack()
						value1.expect("long")
						value2.expect("long")
						self.c.method.code.push_stack(Type("int"))
					case "lconst_0" | "lconst_1":
						self.c.method.code.push_stack(Type("long"))
					case "ldc":
						self.c.method.code.offset += 1
						value = J.const_to_type(consts[int(args[0][1:-1])])
						self.c.method.code.push_stack(value)
					case "ldc_w":
						self.c.method.code.offset += 2
						value = J.const_to_type(consts[int(args[0][1:-1])])
						self.c.method.code.push_stack(value)
					case "ldc2_w":
						self.c.method.code.offset += 2
						value = J.const2_to_type(consts[int(args[0][1:-1])])
						self.c.method.code.push_stack(value)
					case "lload":
						self.c.method.code.offset += 1
						value = self.c.method.code.load_local(int(args[0]))
						value.expect("long")
						self.c.method.code.push_stack(value)
					case "lneg":
						value = self.c.method.code.pop_stack()
						value.expect("long")
						self.c.method.code.push_stack(Type("long"))
					case "lstore":
						self.c.method.code.offset += 1
						value = self.c.method.code.pop_stack()
						value.expect("long")
						self.c.method.code.store_local(int(args[0]), value)
					case "lstore_0" | "lstore_1" | "lstore_2" | "lstore_3":
						value = self.c.method.code.pop_stack()
						value.expect("long")
						self.c.method.code.store_local(int(instr[-1]), value)
					case "multianewarray":
						self.c.method.code.offset += 3
						arraytype = Type(args[0])
						dimensions = int(args[1])
						assert dimensions >= 1, "zero or negative dimensions"
						for i in range(dimensions):
							count = self.c.method.code.pop_stack()
							count.expect("int")
							arraytype = Type("array", ref_type=arraytype)
						self.c.method.code.push_stack(arraytype)
					case "new":
						self.c.method.code.offset += 2
						obj_name = consts[int(args[0][1:-1])][1]
						self.c.method.code.push_stack(Type("object", obj_name=obj_name))
					case "newarray":
						self.c.method.code.offset += 1
						count = self.c.method.code.pop_stack()
						count.expect("int")
						self.c.method.code.push_stack(Type("array", ref_type=Type(args[0])))
					case "nop":
						pass
					case "pop":
						self.c.method.code.pop_stack()
					case "pop2":
						value1 = self.c.method.code.pop_stack()
						if value1.is_category1():
							value2 = self.c.method.code.pop_stack()
							assert value2.is_category1(), "value2 not category 1"
					case "putfield":
						self.c.method.code.offset += 2
						value = self.c.method.code.pop_stack()
						objectref = self.c.method.code.pop_stack()
						objectref.expect(["object", "null"])
					case "putstatic":
						self.c.method.code.offset += 2
						self.c.method.code.pop_stack()
					case "return":
						self.c.method.code.stack.clear()
						self.c.method.code.reachable = False
					case "sipush":
						self.c.method.code.offset += 2
						self.c.method.code.push_stack(Type("int"))
					case "swap":
						value1 = self.c.method.code.pop_stack()
						value2 = self.c.method.code.pop_stack()
						assert value1.is_category1(), "value1 not category 1"
						assert value2.is_category1(), "value1 not category 1"
						self.c.method.code.push_stack(value2)
						self.c.method.code.push_stack(value1)
					case _:
						raise builtins.Exception(f"unknown instruction {instr}")
						assert False, f"unknown instruction {instr}"

				self.c.method.code.offset += 1

				print(f"{"":28}stack:  -> {self.c.method.code.stack}")
				print(f"{"":28}locals: -> {self.c.method.code.locals}")
				
				if not self.c.method.code.reachable:
					print("now unreachable; expecting frame next instruction")

			if depth != self.c.method.code.current_depth:
				print(f"current depth {depth} -> {self.c.method.code.current_depth}")
			
			return True
		return False

	@staticmethod
	def expand_consts(consts: list[list[str]]) -> list[list[str]]:
		for i in range(1, len(consts)):
			if consts[i] is None:
				continue
			elif consts[i][0] == "Utf8":
				# Create unquoted Utf8s
				if consts[i][1].startswith('"') and consts[i][1].endswith('"'):
					#consts[i].append(consts[i][1])
					consts[i][1] = consts[i][1][1:-1] # TODO: remove escaped quotes?
				else:
					pass #consts[i].append('"' + consts[i][1] + '"') # TODO: escape quotes?
			else:
				consts[i] = [consts[i][0]] + consts[i][1].split(" ")
		
		changed: bool = True
		while changed:
			changed = False
			for i in reversed(range(1, len(consts))):
				if consts[i] is None or consts[i][0] == "Utf8":
					continue
				for j in range(1, len(consts[i])):
					m: re.Match = re.fullmatch(r"\[(?P<index>\d+)\]", consts[i][j])
					if m:
						index = int(m["index"])
						to_insert = []
						if consts[index][0] == "Utf8":
							to_insert = [consts[index][1]]
						else:
							to_insert = consts[index][1:]
						consts[i] = consts[i][:j] + to_insert + consts[i][j+1:]
						changed = True
		return consts

	@staticmethod
	def read_consts(lines: list[str]) -> list[list[str]]:
		consts: list[list[str]] = []

		for l in lines:
			m: re.Match = re.match(r"\s*\.const \[(?P<index>\d+)\]\s*=\s*(?P<type>\w+)\s(?P<value>[^\r\n]+)", l)
			if m:
				index: int = int(m["index"])
				type: str = m["type"]
				value: str = m["value"]
				while len(consts) <= index:
					consts.append(None)
				consts[index] = [type, value]

		consts = J.expand_consts(consts)

		for i in range(1, len(consts)):
			print(f"{i}\t", consts[i])

		return consts

lines: list[str] = []
with open(path_j_in) as j_in:
	lines = [l for l in j_in]

# First get all consts
consts = J.read_consts(lines)

j: J = J(consts=consts)

errors: list[str] = []
for l in range(len(lines)):
	try:
		line = lines[l]
		comment_start = line.find(";")
		if comment_start >= 0:
			line = line[:comment_start]
		j.parse_line(line)
	except AssertionError as ex:
		error = f"ERROR on line {l+1}: {ex}"
		print(error)
		errors.append(error)

print(f"{len(errors)} error(s)")
for e in errors:
	print(f"\t{e}")
