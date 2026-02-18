from flask import Flask, render_template, request, send_file
from flask_sqlalchemy import SQLAlchemy
from fpdf import FPDF
import os

app = Flask(__name__)

# Configuração do Banco de Dados (usa variável de ambiente no Docker para persistência)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('SQLALCHEMY_DATABASE_URI', 'sqlite:///database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Modelo do Banco de Dados
class Curriculo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))
    profissao = db.Column(db.String(100))
    email = db.Column(db.String(100))
    telefone = db.Column(db.String(20))
    idade = db.Column(db.String(20))
    cidade = db.Column(db.String(100))
    objetivo = db.Column(db.Text)
    escolaridade = db.Column(db.String(100))
    instituicao = db.Column(db.String(150))
    habilidades = db.Column(db.Text)

# Classe PDF com Design Timeline
class PDF_Premium(FPDF):
    def draw_timeline(self, start_y):
        self.set_draw_color(138, 11, 81) # Rosa/Vinho (#8A0B51)
        self.set_line_width(0.8)
        self.line(15, start_y, 15, 275)

    def section_marker(self, y_pos):
        self.set_fill_color(138, 11, 81)
        self.ellipse(13.5, y_pos + 2, 3, 3, 'F') 

    def header_premium(self, dados):
        # Garante valores não nulos
        dados = {k: (v or '') for k, v in dados.items()}

        # Nome estilizado (esquerda)
        self.set_font('Arial', 'B', 28)
        self.set_text_color(138, 11, 81)
        nome_partes = dados['nome'].split(' ', 1)
        self.text(20, 25, nome_partes[0].upper())
        if len(nome_partes) > 1:
            self.text(20, 37, nome_partes[1].upper())

        self.set_font('Arial', '', 14)
        self.set_text_color(30, 30, 30)
        self.text(20, 48, dados['profissao'])

        # Contatos à direita - alinhados verticalmente com o bloco do nome (y 25 a 48)
        self.set_font('Arial', '', 10)
        self.set_text_color(50, 50, 50)
        self.text(145, 25, f"Tel: {dados['telefone']}")
        self.text(145, 33, f"Idade: {dados['idade']}")
        self.text(145, 41, f"Local: {dados['cidade']}")
        self.text(145, 49, f"E-mail: {dados['email']}")
        self.ln(55)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        dados_form = {
            'nome': request.form.get('nome'),
            'profissao': request.form.get('profissao'),
            'telefone': request.form.get('telefone'),
            'idade': request.form.get('idade'),
            'cidade': request.form.get('cidade'),
            'email': request.form.get('email'),
            'objetivo': request.form.get('objetivo'),
            'escolaridade': request.form.get('escolaridade'),
            'instituicao': request.form.get('instituicao'),
            'habilidades': request.form.get('habilidades')
        }

        empresas = request.form.getlist('empresa[]')
        cargos = request.form.getlist('cargo[]')
        periodos = request.form.getlist('periodo[]')
        atividades = request.form.getlist('atividades[]')

        pdf = PDF_Premium()
        pdf.add_page()
        pdf.header_premium(dados_form)
        pdf.draw_timeline(pdf.get_y() - 5)

        # Margem esquerda para conteúdo ficar à direita da timeline (linha em x=15)
        pdf.set_left_margin(25)

        # SOBRE MIM
        pdf.section_marker(pdf.get_y())
        pdf.set_font('Arial', 'B', 12)
        pdf.set_text_color(138, 11, 81)
        pdf.cell(0, 10, "SOBRE MIM", ln=True)
        pdf.set_font('Arial', '', 10); pdf.set_text_color(60, 60, 60)
        objetivo = request.form.get("objetivo", "")
        pdf.multi_cell(0, 5, objetivo or "")

        pdf.ln(8)

        # EXPERIÊNCIA
        if request.form.get('exibir_exp'):
            pdf.section_marker(pdf.get_y())
            pdf.set_font('Arial', 'B', 12); pdf.set_text_color(138, 11, 81)
            pdf.cell(0, 10, "EXPERIÊNCIA", ln=True)

            for i in range(len(empresas)):
                if empresas[i].strip():
                    pdf.set_font('Arial', 'B', 11); pdf.set_text_color(20, 20, 20)
                    pdf.cell(0, 6, f"{empresas[i]} - {cargos[i]}", ln=True)
                    pdf.set_font('Arial', 'I', 9); pdf.set_text_color(100, 100, 100)
                    pdf.cell(0, 5, periodos[i] or "", ln=True)
                    pdf.set_font('Arial', '', 10); pdf.set_text_color(60, 60, 60)
                    pdf.multi_cell(0, 5, atividades[i] if i < len(atividades) else "")
                    pdf.ln(4)

        # EDUCAÇÃO
        if request.form.get('exibir_edu') and dados_form['escolaridade']:
            pdf.ln(4)
            pdf.section_marker(pdf.get_y())
            pdf.set_font('Arial', 'B', 12); pdf.set_text_color(138, 11, 81)
            pdf.cell(0, 10, "EDUCAÇÃO", ln=True)
            pdf.set_font('Arial', 'B', 11); pdf.set_text_color(20, 20, 20)
            pdf.cell(0, 6, dados_form['escolaridade'], ln=True)
            pdf.set_font('Arial', '', 10); pdf.set_text_color(60, 60, 60)
            pdf.cell(0, 5, dados_form['instituicao'] or "", ln=True)
            pdf.ln(8)

        # HABILIDADES
        pdf.section_marker(pdf.get_y())
        pdf.set_font('Arial', 'B', 12); pdf.set_text_color(138, 11, 81)
        pdf.cell(0, 10, "HABILIDADES", ln=True)
        pdf.set_font('Arial', '', 10); pdf.set_text_color(60, 60, 60)
        hab_lista = (dados_form['habilidades'] or "").split(',')
        hab_formatada = "  -  ".join([h.strip() for h in hab_lista if h.strip()])
        pdf.multi_cell(0, 6, hab_formatada or "-")

        pdf_path = "curriculo_final.pdf"
        pdf.output(pdf_path)
        return send_file(pdf_path, as_attachment=True)

    return render_template('index.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)