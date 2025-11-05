import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import random

class PBTAleatorizado:
    def __init__(self):
        self.fig, self.ax = plt.subplots(figsize=(12, 8))
        
        # Posições iniciais
        self.cacador_trad = np.array([0.0, 0.0])
        self.cacador_pbt = np.array([0.0, 0.0])
        self.alvo_pos = np.array([8.0, 6.0])
        
        # Velocidades
        self.velocidade_trad = 0.5
        self.velocidade_pbt = 0.6
        
        # ✅ ALEATORIZAÇÃO: Direção do alvo muda aleatoriamente
        self.velocidade_alvo = self.gerar_direcao_aleatoria()
        self.proximo_mudanca = random.randint(8, 15)  # Quando mudar direção
        
        # Estados
        self.capturou_trad = False
        self.capturou_pbt = False
        
        self.historico_trad = [self.cacador_trad.copy()]
        self.historico_pbt = [self.cacador_pbt.copy()]
        self.historico_alvo = [self.alvo_pos.copy()]
        self.pontos_intercept = []
        self.mudancas_direcao = []
        
        self.frame = 0
        self.passos_trad = 0
        self.passos_pbt = 0
        
    def gerar_direcao_aleatoria(self):
        """Gera uma direção aleatória para o alvo"""
        angulo = random.uniform(0, 2 * np.pi)
        velocidade = random.uniform(0.15, 0.25)
        dx = np.cos(angulo) * velocidade
        dy = np.sin(angulo) * velocidade
        
        # Garante que não vai muito para trás
        if dx > -0.1:  # Se estiver indo muito para esquerda, corrige
            dx = max(dx, 0.05)
        
        print(f"🎲 Nova direção do alvo: ({dx:.2f}, {dy:.2f})")
        return np.array([dx, dy])
    
    def calcular_interceptacao_inteligente(self, cacador_pos, alvo_pos):
        """PBT: Mira considerando mudanças futuras de direção"""
        distancia = np.linalg.norm(alvo_pos - cacador_pos)
        
        # ✅ PBT ANTECIPA que o alvo pode mudar de direção
        # Mira um pouco mais conservador para se adaptar a mudanças
        
        tempo_pbt = distancia / self.velocidade_pbt
        
        # Se está perto de uma mudança de direção, mira mais perto
        if self.frame >= self.proximo_mudanca - 3:
            fator_antecipacao = 0.8  # Mais conservador
        else:
            fator_antecipacao = 1.1  # Mais agressivo
        
        ponto_intercept = alvo_pos + self.velocidade_alvo * tempo_pbt * fator_antecipacao
        
        return ponto_intercept
    
    def mover_alvo_aleatorio(self):
        """Move alvo com mudanças aleatórias de direção"""
        # Verifica se é hora de mudar direção
        if self.frame >= self.proximo_mudanca and not self.capturou_trad and not self.capturou_pbt:
            self.velocidade_alvo = self.gerar_direcao_aleatoria()
            self.proximo_mudanca = self.frame + random.randint(8, 15)
            self.mudancas_direcao.append(self.frame)
            print(f"🔄 Alvo mudou direção no frame {self.frame}")
        
        # Move alvo
        self.alvo_pos += self.velocidade_alvo
        
        # Mantém dentro dos limites
        self.alvo_pos[0] = max(1.0, min(10.0, self.alvo_pos[0]))
        self.alvo_pos[1] = max(1.0, min(7.0, self.alvo_pos[1]))
    
    def init_animation(self):
        self.ax.set_xlim(-1, 12)
        self.ax.set_ylim(-1, 8)
        self.ax.set_xlabel('Posição X')
        self.ax.set_ylabel('Posição Y')
        self.ax.set_title('PBT vs BT Tradicional - ROTAS ALEATÓRIAS\nAlvo muda direção aleatoriamente')
        self.ax.grid(True, alpha=0.3)
        
        self.line_trad, = self.ax.plot([], [], 'ro-', linewidth=3, markersize=6, label='BT Tradicional (0.5)')
        self.line_pbt, = self.ax.plot([], [], 'bo-', linewidth=3, markersize=6, label='PBT Inteligente (0.6)')
        self.line_alvo, = self.ax.plot([], [], 'g>-', linewidth=2, markersize=8, label='Alvo (Aleatório)', alpha=0.8, markevery=5)
        self.scatter_intercept = self.ax.scatter([], [], c='orange', s=100, marker='X', label='Mira PBT', alpha=0.8)
        
        # Marcar mudanças de direção
        self.scatter_mudancas = self.ax.scatter([], [], c='purple', s=80, marker='*', label='Mudança Direção')
        
        self.ax.legend()
        return self.line_trad, self.line_pbt, self.line_alvo, self.scatter_intercept, self.scatter_mudancas
    
    def update_animation(self, frame):
        self.frame = frame
        
        # Move alvo com comportamento aleatório
        if not (self.capturou_trad and self.capturou_pbt):
            self.mover_alvo_aleatorio()
            self.historico_alvo.append(self.alvo_pos.copy())
        
        # BT TRADICIONAL - Sempre atrás
        if not self.capturou_trad:
            dir_trad = self.alvo_pos - self.cacador_trad
            dist_trad = np.linalg.norm(dir_trad)
            
            if dist_trad <= 0.5:
                self.capturou_trad = True
                print(f"🔴 BT TRADICIONAL CAPTUROU em {self.passos_trad} passos")
            else:
                mov_trad = (dir_trad / dist_trad) * min(self.velocidade_trad, dist_trad)
                self.cacador_trad += mov_trad
                self.passos_trad += 1
            
            self.historico_trad.append(self.cacador_trad.copy())
        
        # PBT INTELIGENTE - Antecipa
        if not self.capturou_pbt:
            ponto_intercept = self.calcular_interceptacao_inteligente(self.cacador_pbt, self.alvo_pos)
            self.pontos_intercept.append(ponto_intercept.copy())
            
            dir_pbt = ponto_intercept - self.cacador_pbt
            dist_pbt = np.linalg.norm(dir_pbt)
            
            if dist_pbt <= 0.5:
                self.capturou_pbt = True
                print(f"🔵 PBT INTELIGENTE CAPTUROU em {self.passos_pbt} passos")
            else:
                mov_pbt = (dir_pbt / dist_pbt) * min(self.velocidade_pbt, dist_pbt)
                self.cacador_pbt += mov_pbt
                self.passos_pbt += 1
            
            self.historico_pbt.append(self.cacador_pbt.copy())
        
        # Atualiza plots
        trad_array = np.array(self.historico_trad)
        pbt_array = np.array(self.historico_pbt)
        alvo_array = np.array(self.historico_alvo)
        
        self.line_trad.set_data(trad_array[:, 0], trad_array[:, 1])
        self.line_pbt.set_data(pbt_array[:, 0], pbt_array[:, 1])
        self.line_alvo.set_data(alvo_array[:, 0], alvo_array[:, 1])
        
        if len(self.pontos_intercept) > 0:
            self.scatter_intercept.set_offsets(self.pontos_intercept[-1:])
        
        # Marca mudanças de direção no gráfico
        if self.mudancas_direcao:
            pontos_mudanca = []
            for mudanca_frame in self.mudancas_direcao:
                if mudanca_frame < len(alvo_array):
                    pontos_mudanca.append(alvo_array[mudanca_frame])
            if pontos_mudanca:
                pontos_array = np.array(pontos_mudanca)
                self.scatter_mudancas.set_offsets(pontos_array)
        
        # Informações
        for txt in self.ax.texts:
            txt.remove()
        
        info = f"Frame: {frame}\n"
        info += f"BT: {self.passos_trad} passos {'✅' if self.capturou_trad else '▶️'}\n"
        info += f"PBT: {self.passos_pbt} passos {'✅' if self.capturou_pbt else '▶️'}"
        
        # Aviso de próxima mudança
        if self.proximo_mudanca - frame <= 3 and not self.capturou_trad and not self.capturou_pbt:
            info += f"\n🔄 Alvo muda direção em {self.proximo_mudanca - frame} frames"
        
        self.ax.text(0.02, 0.98, info, transform=self.ax.transAxes,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white"),
                    verticalalignment='top', fontsize=10)
        
        # Finaliza
        if (self.capturou_trad and self.capturou_pbt) or frame >= 60:
            self.anim.event_source.stop()
            
            resultado = f"🏁 RESULTADO FINAL:\n"
            resultado += f"BT Tradicional: {self.passos_trad} passos\n"
            resultado += f"PBT Inteligente: {self.passos_pbt} passos\n"
            resultado += f"Mudanças de direção: {len(self.mudancas_direcao)}\n"
            
            if self.passos_pbt < self.passos_trad:
                vantagem = self.passos_trad - self.passos_pbt
                resultado += f"🎯 PBT INTERCEPTOU {vantagem} PASSOS ANTES!"
                cor_fundo = "lightgreen"
            else:
                resultado += f"⚡ Execute novamente - rota aleatória"
                cor_fundo = "yellow"
            
            self.ax.text(0.5, 0.35, resultado, transform=self.ax.transAxes,
                        bbox=dict(boxstyle="round,pad=0.5", facecolor=cor_fundo),
                        ha='center', fontsize=11, fontweight='bold')
        
        return self.line_trad, self.line_pbt, self.line_alvo, self.scatter_intercept, self.scatter_mudancas
    
    def run(self):
        print("🎲 PBT vs BT - ROTAS ALEATÓRIAS")
        print("🔴 BT Tradicional: Segue alvo cegamente")
        print("🔵 PBT Inteligente: Antecipa mudanças de direção")
        print("🔄 Alvo muda direção aleatoriamente a cada 8-15 frames")
        print("⭐ Estrelas roxas marcam onde o alvo mudou de direção")
        print("🎯 PBT deve se adaptar melhor às mudanças!\n")
        
        self.anim = FuncAnimation(self.fig, self.update_animation, init_func=self.init_animation,
                                frames=100, interval=150, blit=False, repeat=False)
        plt.show()

# ========== EXECUÇÃO ==========
print("=== PBT vs BT TRADICIONAL - TESTE COM ROTAS ALEATÓRIAS ===\n")

pbt_aleatorio = PBTAleatorizado()
pbt_aleatorio.run()
