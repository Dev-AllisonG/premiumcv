"""Serviço de geração de PDF."""
from fpdf import FPDF

from app.utils import hex_to_rgb


class PDFPremium(FPDF):
    """Gerador de PDF com design timeline."""

    def __init__(self, cor_principal=(138, 11, 81)):
        super().__init__()
        self.cor_principal = cor_principal

    def draw_timeline(self, start_y):
        self.set_draw_color(*self.cor_principal)
        self.set_line_width(0.8)
        self.line(15, start_y, 15, 275)

    def section_marker(self, y_pos):
        self.set_fill_color(*self.cor_principal)
        self.ellipse(13.5, y_pos + 2, 3, 3, 'F')

    def header_premium(self, dados):
        dados = {k: (v or '') for k, v in dados.items()}
        self.set_font('Arial', 'B', 28)
        self.set_text_color(*self.cor_principal)
        nome_partes = dados['nome'].split(' ', 1)
        self.text(20, 25, nome_partes[0].upper())
        if len(nome_partes) > 1:
            self.text(20, 37, nome_partes[1].upper())
        self.set_font('Arial', '', 14)
        self.set_text_color(30, 30, 30)
        self.text(20, 48, dados['profissao'])
        self.set_font('Arial', '', 10)
        self.set_text_color(50, 50, 50)
        self.text(145, 25, f"Tel: {dados['telefone']}")
        self.text(145, 33, f"Idade: {dados['idade']}")
        self.text(145, 41, f"Local: {dados['cidade']}")
        self.text(145, 44, f"E-mail: {dados['email']}")
        self.ln(55)


def gerar_pdf(dados_form, empresas, cargos, periodos, atividades,
              exibir_exp=True, exibir_edu=True, cor_curriculo=None):
    """Gera PDF do currículo."""
    cor_rgb = hex_to_rgb(cor_curriculo)
    pdf = PDFPremium(cor_principal=cor_rgb)
    pdf.add_page()
    pdf.header_premium(dados_form)
    pdf.draw_timeline(pdf.get_y() - 5)
    pdf.set_left_margin(25)

    # SOBRE MIM
    pdf.section_marker(pdf.get_y())
    pdf.set_font('Arial', 'B', 12)
    pdf.set_text_color(*cor_rgb)
    pdf.cell(0, 10, "SOBRE MIM", ln=True)
    pdf.set_font('Arial', '', 10)
    pdf.set_text_color(60, 60, 60)
    pdf.multi_cell(0, 5, dados_form.get('objetivo') or "")

    pdf.ln(8)

    # EXPERIÊNCIA
    if exibir_exp and empresas:
        pdf.section_marker(pdf.get_y())
        pdf.set_font('Arial', 'B', 12)
        pdf.set_text_color(*cor_rgb)
        pdf.cell(0, 10, "EXPERIÊNCIA", ln=True)
        for i in range(len(empresas)):
            if empresas[i].strip():
                pdf.set_font('Arial', 'B', 11)
                pdf.set_text_color(20, 20, 20)
                pdf.cell(0, 6, f"{empresas[i]} - {cargos[i] if i < len(cargos) else ''}", ln=True)
                pdf.set_font('Arial', 'I', 9)
                pdf.set_text_color(100, 100, 100)
                pdf.cell(0, 5, periodos[i] if i < len(periodos) else "", ln=True)
                pdf.set_font('Arial', '', 10)
                pdf.set_text_color(60, 60, 60)
                pdf.multi_cell(0, 5, atividades[i] if i < len(atividades) else "")
                pdf.ln(4)

    # EDUCAÇÃO
    if exibir_edu and dados_form.get('escolaridade'):
        pdf.ln(4)
        pdf.section_marker(pdf.get_y())
        pdf.set_font('Arial', 'B', 12)
        pdf.set_text_color(*cor_rgb)
        pdf.cell(0, 10, "EDUCAÇÃO", ln=True)
        pdf.set_font('Arial', 'B', 11)
        pdf.set_text_color(20, 20, 20)
        pdf.cell(0, 6, dados_form['escolaridade'], ln=True)
        pdf.set_font('Arial', '', 10)
        pdf.set_text_color(60, 60, 60)
        pdf.cell(0, 5, dados_form.get('instituicao') or "", ln=True)
        pdf.ln(8)

    # HABILIDADES
    pdf.section_marker(pdf.get_y())
    pdf.set_font('Arial', 'B', 12)
    pdf.set_text_color(*cor_rgb)
    pdf.cell(0, 10, "HABILIDADES", ln=True)
    pdf.set_font('Arial', '', 10)
    pdf.set_text_color(60, 60, 60)
    hab_lista = (dados_form.get('habilidades') or "").split(',')
    hab_formatada = "  -  ".join([h.strip() for h in hab_lista if h.strip()])
    pdf.multi_cell(0, 6, hab_formatada or "-")

    return pdf
