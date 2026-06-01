# viewmodels/graficosVM.py
import os
from tkinter import filedialog
from models.graficosModel import parse_mca

class GraficosVM:
    def __init__(self):
        self.caminho_mca = None
        self.dados_espectro_atual = None
        self.botoes_da_view = []

    def registrar_botoes(self, lista_botoes):
        """Armazena os botões físicos que vieram da GraficosView."""
        self.botoes_da_view = lista_botoes

    def obter_botoes_registrados(self):
        """Disponibiliza os botões dinâmicos para a MainView colher."""
        return self.botoes_da_view

    def selecionar_mca(self) -> str:
        """Dispara a janela de busca por arquivo e faz o parse através do Model."""
        caminho = filedialog.askopenfilename(
            title="Selecione o arquivo de Espectro",
            filetypes=[("Arquivos de Espectro", "*.mca")]
        )
        if caminho:
            self.caminho_mca = caminho
            dados = parse_mca(caminho)
            
            # 🌟 CALIBRAÇÃO BASEADA PURAMENTE EM DADOS (SEM FORÇAR NOMES)
            if dados and isinstance(dados, dict):
                pontos_calib = dados.get("calibration", [])
                channels = dados.get("channels", [])
                tamanho_vetor = len(channels) if len(channels) > 0 else 2048
                
                # 1. Se o arquivo possui calibração nativa, extrai os coeficientes reais
                if len(pontos_calib) >= 2:
                    import numpy as np
                    ch_elements = [p[0] for p in pontos_calib]
                    en_elements = [p[1] for p in pontos_calib]
                    m, b = np.polyfit(ch_elements, en_elements, 1)
                    dados["a"] = float(m)
                    dados["b"] = float(b)
                    dados["c"] = 0.0
                else:
                    # 2. Caso contrário, aplica o padrão geral do laboratório (ex: 40 keV) de forma limpa
                    dados["a"] = 40.0 / tamanho_vetor
                    dados["b"] = 0.0
                    dados["c"] = 0.0
                
                # Injeta o vetor do Eixo X convertido matematicamente para consistência visual
                import numpy as np
                eixo_canais = np.arange(tamanho_vetor)
                dados["canais"] = (dados["c"] * (eixo_canais ** 2)) + (dados["a"] * eixo_canais) + dados["b"]
                dados["calibrado"] = True
            
            self.dados_espectro_atual = dados
            return os.path.basename(caminho)
        return ""

    def obter_dados_espectro(self):
        """Retorna os metadados e contagens estruturados para a View renderizar."""
        if self.dados_espectro_atual is None:
            return None
        return self.dados_espectro_atual

    def realizar_comparacao(self, dados_do_banco, canal_inicial=20, threshold_percentual=0.02):
        """
        Pega o espectro atual e solicita o ranking aplicando os filtros de tolerância.
        """
        if self.dados_espectro_atual is None:
            return []
            
        from models.graficosModel import buscar_e_rankear_espectros
        
        # Repassa os parâmetros de ruído para o motor do Model
        ranking = buscar_e_rankear_espectros(
            self.dados_espectro_atual, 
            dados_do_banco,
            canal_inicial=canal_inicial,
            threshold_percentual=threshold_percentual
        )
        return ranking
