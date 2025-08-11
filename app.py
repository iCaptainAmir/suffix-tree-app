from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

class Node:
    def __init__(self, start, end, node_id):
        self.children = {}
        self.start = start
        self.end = end
        self.suffix_link = None
        self.id = node_id

class SuffixTreeDetailedEducational:
    def __init__(self, text):
        self.text = text
        self.n = len(text)
        self.node_counter = 0
        self.log = []
        self.root = Node(None, None, self.new_node_id())
        self.root.suffix_link = self.root
        self.build()

    def new_node_id(self):
        res = self.node_counter
        self.node_counter += 1
        return res

    def get_edge_label(self, node):
        end_index = node.end if node.end is not None else self.position + 1
        return self.text[node.start:end_index]

    def log_step(self, title, description, rule=None, is_decision=False):
        # 1. ثبت وضعیت و پیام
        state_info = {
            'phase': self.position + 1,
            'character': self.text[self.position] if self.position > -1 else '-',
            'remainder': self.remainder,
            'active_node': self.active_node.id,
            'active_edge': self.text[self.active_edge] if self.active_length > 0 else 'N/A',
            'active_length': self.active_length,
        }
        
        # 2. ثبت ساختار کامل درخت
        nodes, edges = [], []
        q = [self.root]
        visited = {self.root.id}
        while q:
            node = q.pop(0)
            nodes.append({'id': node.id, 'label': f"N{node.id}"})
            for child in node.children.values():
                if child.id not in visited:
                    edge_label = self.get_edge_label(child)
                    edges.append({'from': node.id, 'to': child.id, 'label': edge_label})
                    q.append(child)
                    visited.add(child.id)
        
        self.log.append({
            'type': 'step',
            'title': title,
            'description': description,
            'rule': rule,
            'is_decision': is_decision,
            'state_info': state_info,
            'tree_snapshot': {'nodes': nodes, 'edges': edges, 'active_node_id': self.active_node.id}
        })

    def build(self):
        self.position = -1
        self.remainder = 0
        self.active_node = self.root
        self.active_edge = 0
        self.active_length = 0
        self.last_new_node = None
        
        self.log_step("شروع الگوریتم", "درخت اولیه فقط شامل گره ریشه (N0) است.")

        for i in range(self.n):
            self.position = i
            self.remainder += 1
            self.log_step(f"شروع فاز {i+1}", f"پردازش کاراکتر <b style='color:#61afef;'>'{self.text[i]}'</b>. متغیر <b>remainder</b> به {self.remainder} افزایش یافت.")
            
            self.last_new_node = None
            while self.remainder > 0:
                self.log_step("شروع حلقه تکرار (Trick)", f"تا زمانی که remainder ({self.remainder}) بزرگتر از صفر است، ادامه می‌دهیم.")

                if self.active_length == 0:
                    self.active_edge = self.position
                    self.log_step("بررسی Active Point", "چون <b>active_length</b> صفر است، جستجو را از گره فعال فعلی (N" + str(self.active_node.id) + ") شروع می‌کنیم.")

                active_edge_char = self.text[self.active_edge]
                
                self.log_step("بررسی یال خروجی", f"آیا یالی از گره فعال (N{self.active_node.id}) با کاراکتر '{active_edge_char}' شروع می‌شود؟", is_decision=True)

                if active_edge_char not in self.active_node.children:
                    self.log_step("نتیجه: خیر", "هیچ یالی با این کاراکتر وجود ندارد.", rule=2)
                    self.active_node.children[active_edge_char] = Node(self.position, None, self.new_node_id())
                    self.log_step("اقدام: برگ جدید ایجاد شد", f"یک برگ جدید برای پسوند شروع شده با '{self.text[self.position]}' ایجاد می‌کنیم.")
                    if self.last_new_node:
                        self.last_new_node.suffix_link = self.active_node
                        self.log_step("اتصال لینک پسوندی", f"لینک پسوندی گره‌ای که قبلاً ساخته بودیم (N{self.last_new_node.id}) را به گره فعال فعلی (N{self.active_node.id}) متصل می‌کنیم.")
                    self.last_new_node = None
                else:
                    self.log_step("نتیجه: بله", "یک یال با این کاراکتر وجود دارد. اکنون باید مسیر را بررسی کنیم.")
                    next_node = self.active_node.children[active_edge_char]
                    edge_end = next_node.end if next_node.end is not None else self.position + 1
                    edge_len = edge_end - next_node.start

                    if self.active_length >= edge_len:
                        self.log_step("بررسی Walk Down", f"آیا <b>active_length ({self.active_length})</b> بزرگتر یا مساوی طول یال ({edge_len}) است؟ بله.", is_decision=True)
                        self.active_node = next_node
                        self.active_edge += edge_len
                        self.active_length -= edge_len
                        self.log_step("اقدام: حرکت به پایین (Walk Down)", "کل یال را طی کرده و به گره بعدی (N" + str(next_node.id) + ") می‌رویم. مقادیر Active Point به‌روزرسانی شدند.")
                        continue # حلقه را از نو با گره فعال جدید شروع می‌کنیم

                    self.log_step("بررسی کاراکتر بعدی", f"آیا کاراکتر بعدی در مسیر ('{self.text[next_node.start + self.active_length]}') با کاراکتر فعلی فاز ('{self.text[self.position]}') یکی است؟", is_decision=True)
                    
                    if self.text[next_node.start + self.active_length] == self.text[self.position]:
                        self.log_step("نتیجه: بله (قانون ۳)", "کاراکتر از قبل در مسیر وجود دارد. این به معنی پایان این فاز است (Show-stopper).", rule=3)
                        self.active_length += 1
                        self.log_step("اقدام: افزایش Active Length", f"فقط <b>active_length</b> را به {self.active_length} افزایش می‌دهیم و منتظر فاز بعدی می‌مانیم.")
                        if self.last_new_node: self.last_new_node.suffix_link = self.active_node
                        break
                    else:
                        self.log_step("نتیجه: خیر (قانون ۲)", "کاراکترها متفاوت هستند. باید این یال را بشکنیم.", rule=2)
                        split_node = Node(next_node.start, next_node.start + self.active_length, self.new_node_id())
                        self.active_node.children[active_edge_char] = split_node
                        new_leaf = Node(self.position, None, self.new_node_id())
                        split_node.children[self.text[self.position]] = new_leaf
                        next_node.start += self.active_length
                        split_node.children[self.text[next_node.start]] = next_node
                        self.log_step("اقدام: شکستن یال", f"یک گره داخلی جدید (N{split_node.id}) ایجاد شد. یک برگ جدید برای کاراکتر فعلی ('{self.text[self.position]}') به آن متصل شد و بقیه یال قدیمی نیز به آن متصل شد.")
                        if self.last_new_node:
                            self.last_new_node.suffix_link = split_node
                            self.log_step("اتصال لینک پسوندی", f"لینک پسوندی گره قبلی (N{self.last_new_node.id}) به گره جدیدی که از شکستن یال ایجاد شد (N{split_node.id}) متصل می‌شود.")
                        self.last_new_node = split_node
                
                self.remainder -= 1
                self.log_step("پایان تکرار", f"یک پسوند با موفقیت اضافه شد. <b>remainder</b> به {self.remainder} کاهش یافت.")
                if self.active_node == self.root and self.active_length > 0:
                    self.active_length -= 1
                    self.active_edge = self.position - self.remainder + 1
                    self.log_step("آپدیت Active Point", "چون در ریشه هستیم، Active Point را برای تکرار بعدی تنظیم می‌کنیم.")
                elif self.active_node != self.root:
                    self.active_node = self.active_node.suffix_link
                    self.log_step("دنبال کردن لینک پسوندی", f"برای آماده شدن برای تکرار بعدی، از طریق لینک پسوندی به گره N{self.active_node.id} می‌رویم.")
        
        self.log.append({'type': 'final_message', 'message': 'ساخت درخت به پایان رسید!'})

# --- بخش Flask API (بدون تغییر) ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/build_tree', methods=['POST'])
def build_tree_api():
    try:
        data = request.json; text = data.get('text', '')
        if not text: return jsonify({'success': False, 'error': 'رشته ورودی نمی‌تواند خالی باشد.'})
        if not text.endswith('$'): text += '$'
        tree = SuffixTreeDetailedEducational(text)
        return jsonify({'success': True, 'steps': tree.log})
    except Exception as e:
        return jsonify({'success': False, 'error': f'خطای داخلی سرور: {str(e)}'})

# if __name__ == '__main__':
#     app.run(debug=True)
    