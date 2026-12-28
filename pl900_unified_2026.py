"""Unified PL-900 revision: notes, flashcards, multiple-choice and mock exam."""
import random, json, tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from pl900_cards import CARDS
from pl900_mcq_bank_2026 import QUESTIONS
from pl900_notes_2026 import NOTES

SAVE=Path.home()/'.pl900_unified_progress.json'
class App:
 def __init__(self,root):
  self.root=root;root.title('PL-900 Complete Revision Hub');root.geometry('1000x760');root.minsize(720,580)
  try:self.history=json.loads(SAVE.read_text(encoding='utf-8'))
  except (OSError,ValueError):self.history={'cards':{},'tests':[]}
  self.history.setdefault('cards',{});self.history.setdefault('tests',[])
  self.topic=tk.StringVar(value='All topics');self.mode=tk.StringVar(value='Practice (instant feedback)');self.length=tk.StringVar(value='15')
  self.card_index=0;self.card_visible=False;self.session=[];self.pos=0;self.results=[];self.locked=False
  header=ttk.Frame(root,padding=12);header.pack(fill='x')
  ttk.Label(header,text='PL-900 Complete Revision Hub',font=('Arial',20,'bold')).pack(anchor='w')
  ttk.Label(header,text='Study notes | Flashcards | Multiple choice | Mock exams | Progress').pack(anchor='w')
  self.tabs=ttk.Notebook(root);self.tabs.pack(fill='both',expand=True,padx=12,pady=8)
  self.frames={}
  for label in ['Study notes','Flashcards','Multiple choice','Progress']:
   frame=ttk.Frame(self.tabs,padding=14);self.tabs.add(frame,text=label);self.frames[label]=frame
  self.make_notes();self.make_cards();self.make_quiz();self.make_progress()
  self.tabs.bind('<<NotebookTabChanged>>',lambda e:self.on_tab())
  ttk.Label(root,text='Original practice content | PL-900 objectives: 18 December 2026 | Not official exam questions').pack(pady=7)
 def save(self):
  try:SAVE.write_text(json.dumps(self.history,indent=2),encoding='utf-8')
  except OSError as e:messagebox.showwarning('Could not save progress',str(e))
 def text(self,parent):
  t=tk.Text(parent,wrap='word',font=('Arial',12),padx=14,pady=14)
  t.pack(fill='both',expand=True,pady=8);t.configure(state='disabled');return t
 def write(self,widget,value):
  widget.configure(state='normal');widget.delete('1.0','end');widget.insert('1.0',value);widget.configure(state='disabled')
 def picker(self,parent,variable,callback,all_topics=False):
  values=(['All topics'] if all_topics else [])+list(CARDS)
  cb=ttk.Combobox(parent,textvariable=variable,values=values,state='readonly',width=28)
  cb.pack(side='left',padx=7);cb.bind('<<ComboboxSelected>>',lambda e:callback());return cb
 def make_notes(self):
  f=self.frames['Study notes'];top=ttk.Frame(f);top.pack(fill='x')
  ttk.Label(top,text='Choose a subject:').pack(side='left')
  self.note_topic=tk.StringVar(value=list(CARDS)[0]);self.picker(top,self.note_topic,self.show_notes)
  self.note_text=self.text(f);self.show_notes()
 def show_notes(self):
  t=self.note_topic.get();items=CARDS[t]
  self.write(self.note_text,t+'\n\n'+NOTES[t]+'\n\nCONCEPT CHECKLIST\n'+'\n'.join('• '+x[0] for x in items))
 def make_cards(self):
  f=self.frames['Flashcards'];top=ttk.Frame(f);top.pack(fill='x')
  ttk.Label(top,text='Topic:').pack(side='left')
  self.card_topic=tk.StringVar(value=list(CARDS)[0]);self.picker(top,self.card_topic,self.reset_card)
  self.card_text=self.text(f)
  bar=ttk.Frame(f);bar.pack(fill='x')
  for name,fn in [('Previous',lambda:self.step_card(-1)),('Reveal / hide',self.toggle_card),('Next',lambda:self.step_card(1)),('Random',self.random_card),('Learnt',lambda:self.mark_card(True)),('Review again',lambda:self.mark_card(False))]:
   ttk.Button(bar,text=name,command=fn).pack(side='left',padx=4)
  self.show_card()
 def reset_card(self):self.card_index=0;self.card_visible=False;self.show_card()
 def show_card(self):
  topic=self.card_topic.get();items=CARDS[topic];name,q,a=items[self.card_index%len(items)]
  self.write(self.card_text,f'{topic} | Card {self.card_index+1}/{len(items)}\n\n{q}\n\n'+(a if self.card_visible else '[Answer hidden]'))
 def step_card(self,delta):self.card_index=(self.card_index+delta)%len(CARDS[self.card_topic.get()]);self.card_visible=False;self.show_card()
 def toggle_card(self):self.card_visible=not self.card_visible;self.show_card()
 def random_card(self):self.card_index=random.randrange(len(CARDS[self.card_topic.get()]));self.card_visible=False;self.show_card()
 def mark_card(self,yes):
  name=CARDS[self.card_topic.get()][self.card_index][0];self.history['cards'][self.card_topic.get()+'::'+name]=yes;self.save();self.step_card(1)
 def make_quiz(self):
  f=self.frames['Multiple choice'];top=ttk.Frame(f);top.pack(fill='x')
  ttk.Label(top,text='Mode:').pack(side='left')
  ttk.Combobox(top,textvariable=self.mode,values=['Practice (instant feedback)','Mock exam (results at end)'],state='readonly',width=27).pack(side='left',padx=4)
  ttk.Label(top,text='Topic:').pack(side='left',padx=(8,0));self.picker(top,self.topic,lambda:None,True)
  ttk.Label(top,text='Number:').pack(side='left',padx=(8,0))
  ttk.Combobox(top,textvariable=self.length,values=['5','10','15','25','34','50','100','166'],state='readonly',width=5).pack(side='left',padx=4)
  ttk.Button(top,text='Start test',command=self.start_test).pack(side='left',padx=4)
  self.quiz_area=ttk.Frame(f);self.quiz_area.pack(fill='both',expand=True,pady=12)
  self.start_test()
 def clear_quiz(self):
  for w in self.quiz_area.winfo_children():w.destroy()
 def start_test(self):
  pool=[q for q in QUESTIONS if self.topic.get()=='All topics' or q[0]==self.topic.get()]
  random.shuffle(pool);self.session=pool[:min(int(self.length.get()),len(pool))]
  self.pos=0;self.results=[];self.show_question()
 def show_question(self):
  self.clear_quiz()
  if self.pos>=len(self.session):self.show_results();return
  self.locked=False
  topic,q,choices,correct,explanation=self.session[self.pos]
  ttk.Label(self.quiz_area,text=f'Question {self.pos+1}/{len(self.session)} | {topic}',font=('Arial',13,'bold')).pack(anchor='w',pady=(0,14))
  ttk.Label(self.quiz_area,text=q,font=('Arial',14),wraplength=840).pack(anchor='w',pady=(0,10))
  ttk.Label(self.quiz_area,text='Select ONE' if len(correct)==1 else f'Select {len(correct)}').pack(anchor='w',pady=(0,10))
  self.order=list(range(4));random.shuffle(self.order)
  self.vars=[tk.BooleanVar(value=False) for _ in range(4)];self.rows=[]
  for i,original in enumerate(self.order):
   row=tk.Frame(self.quiz_area,bg='#eef3f8',padx=8,pady=6);row.pack(fill='x',pady=3)
   cb=tk.Checkbutton(row,text='ABCD'[i]+'. '+choices[original],variable=self.vars[i],bg='#eef3f8',anchor='w',justify='left',wraplength=780,command=lambda j=i:self.choose(j))
   cb.pack(fill='x');self.rows.append((row,cb))
  self.feedback=tk.Label(self.quiz_area,text='',anchor='w',justify='left',wraplength=810)
  self.feedback.pack(fill='x',pady=12)
  buttons=ttk.Frame(self.quiz_area);buttons.pack(anchor='w')
  self.check_btn=ttk.Button(buttons,text='Check answer' if self.mode.get().startswith('Practice') else 'Save answer',command=self.check)
  self.check_btn.pack(side='left',padx=4)
  self.next_btn=ttk.Button(buttons,text='Next',command=self.next_question,state='disabled');self.next_btn.pack(side='left',padx=4)
 def choose(self,i):
  if self.locked:return
  if len(self.session[self.pos][3])==1 and self.vars[i].get():
   for j,v in enumerate(self.vars):
    if j!=i:v.set(False)
 def check(self):
  if self.locked:return
  selected={self.order[i] for i,v in enumerate(self.vars) if v.get()}
  if not selected:messagebox.showinfo('Select an answer','Choose at least one answer.');return
  topic,q,choices,correct,explanation=self.session[self.pos]
  right=set(correct);success=(selected==right)
  self.results.append((topic,q,choices,selected,right,explanation,success))
  self.locked=True;self.check_btn.configure(state='disabled');self.next_btn.configure(state='normal')
  for i,(row,cb) in enumerate(self.rows):
   if self.mode.get().startswith('Practice'):
    original=self.order[i];colour='#c6f0cf' if original in right else ('#f7c8c8' if original in selected else '#eef3f8')
    row.configure(bg=colour);cb.configure(bg=colour)
   cb.configure(state='disabled')
  if self.mode.get().startswith('Practice'):
   self.feedback.configure(text=('CORRECT. ' if success else 'INCORRECT. ')+explanation,bg='#c6f0cf' if success else '#f7c8c8')
  else:self.feedback.configure(text='Answer saved. Feedback will appear after the final question.')
 def next_question(self):self.pos+=1;self.show_question()
 def show_results(self):
  total=len(self.results);score=sum(r[6] for r in self.results);pct=round(score/total*100) if total else 0
  ttk.Label(self.quiz_area,text=f'Result: {score}/{total} ({pct}%)',font=('Arial',19,'bold')).pack(anchor='w')
  ttk.Label(self.quiz_area,text='This practice percentage is not an official exam score.').pack(anchor='w',pady=8)
  t=self.text(self.quiz_area)
  lines=[]
  for n,(topic,q,choices,selected,right,explanation,success) in enumerate(self.results,1):
   lines.extend([f'{n}. {q}', 'CORRECT' if success else 'INCORRECT','Your answer: '+', '.join(choices[i] for i in sorted(selected)),'Correct answer: '+', '.join(choices[i] for i in sorted(right)),explanation,''])
  self.write(t,'\n'.join(lines))
  self.history['tests'].append({'score':score,'total':total,'percent':pct});self.history['tests']=self.history['tests'][-100:];self.save()
  ttk.Button(self.quiz_area,text='Start another test',command=self.start_test).pack()
 def make_progress(self):
  f=self.frames['Progress'];self.progress_text=self.text(f)
  ttk.Button(f,text='Refresh progress',command=self.show_progress).pack(anchor='w')
 def show_progress(self):
  lines=['FLASHCARDS']
  for topic,items in CARDS.items():
   learnt=sum(self.history['cards'].get(topic+'::'+name) is True for name,_,_ in items)
   lines.append(f'{topic}: {learnt}/{len(items)} learnt')
  lines.append('\nRECENT TESTS')
  for x in self.history['tests'][-10:]:lines.append(f"{x['score']}/{x['total']} ({x['percent']}%)")
  if not self.history['tests']:lines.append('No completed tests yet.')
  self.write(self.progress_text,'\n'.join(lines))
 def on_tab(self):
  if self.tabs.tab(self.tabs.select(),'text')=='Progress':self.show_progress()

if __name__=='__main__':
 root=tk.Tk();App(root);root.mainloop()
