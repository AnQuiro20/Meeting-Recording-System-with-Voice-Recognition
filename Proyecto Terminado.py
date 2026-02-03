"""
Sistema de Registro de Reuniones con Reconocimiento de Voz
Autor: [Andres Quiros]
Descripción: Sistema para registrar minutas de reuniones con reconocimiento de voz
             y generación de reportes estadísticos.
"""

from typing import Dict, List, Tuple, Optional
from datetime import datetime
import collections
from dataclasses import dataclass
from enum import Enum
import json
import os

try:
    from speech_recognition import Microphone, Recognizer, UnknownValueError, RequestError
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    print("Advertencia: speech_recognition no está instalado. Usa: pip install SpeechRecognition")


class ReportType(Enum):
    """Tipos de reportes disponibles"""
    FULL_DETAIL = 1
    WORD_COUNT = 2
    PARTICIPATION_COUNT = 3


@dataclass
class MeetingEntry:
    """Estructura para almacenar una intervención en la reunión"""
    section: str
    subsection: str
    participant: str
    timestamp: datetime
    text: str
    word_count: int = 0
    
    def __post_init__(self):
        """Calcula el conteo de palabras automáticamente"""
        self.word_count = len(self.text.split()) if self.text else 0
    
    def to_dict(self) -> dict:
        """Convierte a diccionario para serialización"""
        return {
            'section': self.section,
            'subsection': self.subsection,
            'participant': self.participant,
            'timestamp': self.timestamp.isoformat(),
            'text': self.text,
            'word_count': self.word_count
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'MeetingEntry':
        """Crea un MeetingEntry desde un diccionario"""
        return cls(
            section=data['section'],
            subsection=data['subsection'],
            participant=data['participant'],
            timestamp=datetime.fromisoformat(data['timestamp']),
            text=data['text']
        )


class MeetingRecorder:
    """Clase principal para grabar y analizar reuniones"""
    
    def __init__(self):
        self.agenda: Dict[str, Dict[str, str]] = {}
        self.participants: List[str] = []
        self.entries: List[MeetingEntry] = []
        
        if SPEECH_RECOGNITION_AVAILABLE:
            self.recognizer = Recognizer()
        else:
            self.recognizer = None
    
    def register_agenda(self) -> None:
        """Registra la agenda de la reunión"""
        print("\n" + "="*50)
        print("REGISTRO DE AGENDA")
        print("="*50)
        
        while True:
            section_name = input("\nNombre del apartado ('fin' para terminar): ").strip()
            
            if section_name.lower() == 'fin':
                if not self.agenda:
                    print("⚠️  La agenda está vacía. ¿Estás seguro? (s/n): ", end='')
                    if input().lower() != 's':
                        continue
                break
            
            if not section_name:
                print("❌ El nombre no puede estar vacío")
                continue
            
            if section_name in self.agenda:
                print("⚠️  Este apartado ya existe. ¿Sobrescribir? (s/n): ", end='')
                if input().lower() != 's':
                    continue
            
            self.agenda[section_name] = {}
            print(f"✅ Apartado '{section_name}' creado")
            
            while True:
                subsection_name = input("  Nombre del subtema ('fin' para terminar): ").strip()
                
                if subsection_name.lower() == 'fin':
                    break
                
                if not subsection_name:
                    print("  ❌ El nombre no puede estar vacío")
                    continue
                
                self.agenda[section_name][subsection_name] = {}
                print(f"  ✅ Subtema '{subsection_name}' agregado")
    
    def register_participants(self) -> None:
        """Registra los participantes de la reunión"""
        print("\n" + "="*50)
        print("REGISTRO DE PARTICIPANTES")
        print("="*50)
        
        while True:
            participant_name = input("\nNombre del participante ('fin' para terminar): ").strip()
            
            if participant_name.lower() == 'fin':
                if not self.participants:
                    print("⚠️  No hay participantes registrados")
                else:
                    print(f"✅ {len(self.participants)} participantes registrados")
                break
            
            if not participant_name:
                print("❌ El nombre no puede estar vacío")
                continue
            
            if participant_name in self.participants:
                print("⚠️  Este participante ya está registrado")
                continue
            
            self.participants.append(participant_name)
            print(f"✅ Participante '{participant_name}' registrado")
    
    def _select_from_menu(self, items: list, item_type: str = "item") -> Optional[Tuple[int, str]]:
        """Muestra un menú numerado y permite selección"""
        if not items:
            print(f"❌ No hay {item_type}s disponibles")
            return None
        
        print(f"\n{'-'*30}")
        print(f"{item_type.upper()}S DISPONIBLES:")
        print('-'*30)
        
        for idx, item in enumerate(items, 1):
            print(f"{idx:3d}. {item}")
        
        while True:
            try:
                choice = input(f"\nSelecciona {item_type} (número) o '0' para cancelar: ").strip()
                
                if choice == '0':
                    return None
                
                idx = int(choice) - 1
                
                if 0 <= idx < len(items):
                    return idx, items[idx]
                else:
                    print(f"❌ Por favor selecciona un número entre 1 y {len(items)}")
            
            except ValueError:
                print("❌ Entrada inválida. Por favor ingresa un número.")
    
    def select_agenda_item(self) -> Optional[Tuple[str, str]]:
        """Permite seleccionar un apartado y subtema de la agenda"""
        if not self.agenda:
            print("❌ La agenda está vacía")
            return None
        
        # Seleccionar apartado
        sections = list(self.agenda.keys())
        result = self._select_from_menu(sections, "apartado")
        
        if result is None:
            return None
        
        section_idx, section_name = result
        
        # Seleccionar subtema
        subsections = list(self.agenda[section_name].keys())
        result = self._select_from_menu(subsections, "subtema")
        
        if result is None:
            return None
        
        subsection_idx, subsection_name = result
        
        return section_name, subsection_name
    
    def record_session(self) -> None:
        """Inicia la grabación de la sesión"""
        if not self.agenda:
            print("❌ Primero debes registrar la agenda")
            return
        
        if not self.participants:
            print("❌ Primero debes registrar los participantes")
            return
        
        if not SPEECH_RECOGNITION_AVAILABLE:
            print("❌ speech_recognition no está disponible")
            print("Instala con: pip install SpeechRecognition")
            return
        
        print("\n" + "="*50)
        print("GRABACIÓN DE SESIÓN")
        print("="*50)
        print("Configurando micrófono...")
        
        with Microphone() as source:
            # Calibrar para ruido ambiental
            print("Calibrando micrófono (5 segundos de silencio)...")
            self.recognizer.adjust_for_ambient_noise(source, duration=5)
            print("✅ Micrófono calibrado")
            
            session_number = 1
            
            while True:
                print(f"\n{'#'*30}")
                print(f"INTERVENCIÓN #{session_number}")
                print('#'*30)
                
                # Seleccionar punto de agenda
                agenda_selection = self.select_agenda_item()
                if agenda_selection is None:
                    print("❌ Selección cancelada")
                    break
                
                section, subsection = agenda_selection
                print(f"\n📌 Punto: {section} > {subsection}")
                
                # Seleccionar participante
                participant_idx = self._select_from_menu(self.participants, "participante")
                if participant_idx is None:
                    print("❌ Selección cancelada")
                    break
                
                _, participant = participant_idx
                print(f"🎤 Participante: {participant}")
                
                # Grabación de audio
                print("\n🎤 Habla ahora (grabando por 10 segundos)...")
                try:
                    audio_data = self.recognizer.record(source, duration=10)
                    text = self.recognizer.recognize_google(audio_data, language="es")
                    
                    # Crear entrada
                    entry = MeetingEntry(
                        section=section,
                        subsection=subsection,
                        participant=participant,
                        timestamp=datetime.now(),
                        text=text
                    )
                    
                    self.entries.append(entry)
                    
                    print(f"\n✅ Intervención registrada:")
                    print(f"   Texto: {text[:50]}..." if len(text) > 50 else f"   Texto: {text}")
                    print(f"   Palabras: {entry.word_count}")
                
                except UnknownValueError:
                    print("❌ No se pudo entender el audio")
                    continue
                except RequestError as e:
                    print(f"❌ Error en el servicio de reconocimiento: {e}")
                    continue
                except Exception as e:
                    print(f"❌ Error inesperado: {e}")
                    continue
                
                # Continuar o terminar
                print("\n¿Qué deseas hacer?")
                print("1. Nueva intervención")
                print("2. Terminar sesión")
                print("3. Cancelar última intervención")
                
                choice = input("\nOpción (1-3): ").strip()
                
                if choice == '2':
                    print("✅ Sesión finalizada")
                    break
                elif choice == '3':
                    if self.entries:
                        removed = self.entries.pop()
                        print(f"❌ Última intervención eliminada: {removed.text[:30]}...")
                        session_number -= 1
                    else:
                        print("❌ No hay intervenciones para eliminar")
                else:
                    session_number += 1
    
    def generate_full_report(self) -> None:
        """Genera reporte detallado de todas las intervenciones"""
        print("\n" + "="*60)
        print("REPORTE COMPLETO DE LA REUNIÓN")
        print("="*60)
        
        if not self.entries:
            print("📭 No hay intervenciones registradas")
            return
        
        # Agrupar por apartado
        grouped = collections.defaultdict(list)
        for entry in self.entries:
            grouped[entry.section].append(entry)
        
        for section, entries in grouped.items():
            print(f"\n{'='*40}")
            print(f"APARTADO: {section}")
            print('='*40)
            
            # Agrupar por subtema dentro del apartado
            sub_grouped = collections.defaultdict(list)
            for entry in entries:
                sub_grouped[entry.subsection].append(entry)
            
            for subsection, sub_entries in sub_grouped.items():
                print(f"\n📋 Subtema: {subsection}")
                print('-'*30)
                
                for entry in sub_entries:
                    print(f"  👤 {entry.participant}")
                    print(f"    🕒 {entry.timestamp.strftime('%H:%M:%S')}")
                    print(f"    💬 {entry.text}")
                    print(f"    📊 {entry.word_count} palabras")
                    print()
    
    def generate_word_count_report(self) -> None:
        """Genera reporte de conteo de palabras por participante"""
        print("\n" + "="*50)
        print("REPORTE DE CONTEO DE PALABRAS")
        print("="*50)
        
        if not self.entries:
            print("📭 No hay intervenciones registradas")
            return
        
        # Calcular totales por participante
        word_counts = collections.Counter()
        participation_counts = collections.Counter()
        
        for entry in self.entries:
            word_counts[entry.participant] += entry.word_count
            participation_counts[entry.participant] += 1
        
        # Ordenar por palabras (descendente)
        sorted_participants = sorted(
            word_counts.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        print("\n🏆 RANKING DE PARTICIPACIÓN (por palabras):")
        print("-" * 40)
        print(f"{'Participante':<20} {'Palabras':>10} {'Interv.':>8} {'Promedio':>10}")
        print("-" * 40)
        
        total_words = 0
        for participant, words in sorted_participants:
            interventions = participation_counts[participant]
            avg_words = words / interventions if interventions > 0 else 0
            total_words += words
            
            print(f"{participant:<20} {words:>10} {interventions:>8} {avg_words:>10.1f}")
        
        print("-" * 40)
        print(f"{'TOTAL':<20} {total_words:>10} {len(self.entries):>8}")
        
        # Estadísticas adicionales
        print("\n📈 ESTADÍSTICAS:")
        print(f"• Total intervenciones: {len(self.entries)}")
        print(f"• Total palabras: {total_words}")
        print(f"• Promedio palabras/intervención: {total_words/len(self.entries):.1f}")
    
    def generate_participation_report(self) -> None:
        """Genera reporte de participaciones por punto de agenda"""
        print("\n" + "="*60)
        print("REPORTE DE PARTICIPACIONES POR PUNTO DE AGENDA")
        print("="*60)
        
        if not self.entries:
            print("📭 No hay intervenciones registradas")
            return
        
        # Estructura: Agenda -> Subtema -> Participante -> Conteo
        structure = collections.defaultdict(
            lambda: collections.defaultdict(collections.Counter)
        )
        
        for entry in self.entries:
            structure[entry.section][entry.subsection][entry.participant] += 1
        
        print("\n📊 RESUMEN POR PUNTO DE AGENDA:")
        print("-" * 60)
        
        for section, subsections in structure.items():
            print(f"\n📁 APARTADO: {section}")
            print("~" * 40)
            
            for subsection, participants in subsections.items():
                print(f"\n  📋 Subtema: {subsection}")
                print("  " + "-" * 30)
                
                # Ordenar participantes por participaciones (descendente)
                sorted_participants = sorted(
                    participants.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
                
                for participant, count in sorted_participants:
                    print(f"    👤 {participant}: {count} participaciones")
    
    def save_data(self, filename: str = "meeting_data.json") -> bool:
        """Guarda los datos de la reunión en un archivo JSON"""
        try:
            data = {
                'agenda': self.agenda,
                'participants': self.participants,
                'entries': [entry.to_dict() for entry in self.entries]
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Datos guardados en {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Error al guardar datos: {e}")
            return False
    
    def load_data(self, filename: str = "meeting_data.json") -> bool:
        """Carga los datos de la reunión desde un archivo JSON"""
        try:
            if not os.path.exists(filename):
                print(f"❌ Archivo {filename} no encontrado")
                return False
            
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.agenda = data.get('agenda', {})
            self.participants = data.get('participants', [])
            
            # Convertir entradas a objetos MeetingEntry
            self.entries = []
            for entry_data in data.get('entries', []):
                self.entries.append(MeetingEntry.from_dict(entry_data))
            
            print(f"✅ Datos cargados desde {filename}")
            print(f"   • Agenda: {len(self.agenda)} apartados")
            print(f"   • Participantes: {len(self.participants)}")
            print(f"   • Intervenciones: {len(self.entries)}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error al cargar datos: {e}")
            return False
    
    def show_summary(self) -> None:
        """Muestra un resumen del estado actual"""
        print("\n" + "="*50)
        print("RESUMEN DEL ESTADO ACTUAL")
        print("="*50)
        
        print(f"\n📅 AGENDA: {len(self.agenda)} apartados")
        for section, subsections in self.agenda.items():
            print(f"  • {section}: {len(subsections)} subtemas")
        
        print(f"\n👥 PARTICIPANTES: {len(self.participants)}")
        if self.participants:
            print("  " + ", ".join(self.participants))
        
        print(f"\n🎤 INTERVENCIONES: {len(self.entries)}")
        if self.entries:
            total_words = sum(entry.word_count for entry in self.entries)
            print(f"  • Total palabras: {total_words}")
            print(f"  • Promedio palabras: {total_words/len(self.entries):.1f}")
            
            # Últimas 3 intervenciones
            print("\n  ÚLTIMAS INTERVENCIONES:")
            for entry in self.entries[-3:]:
                time_str = entry.timestamp.strftime("%H:%M")
                print(f"    • {time_str} - {entry.participant}: {entry.text[:40]}...")


def main():
    """Función principal del programa"""
    print("\n" + "="*60)
    print("SISTEMA DE REGISTRO DE REUNIONES CON RECONOCIMIENTO DE VOZ")
    print("="*60)
    
    recorder = MeetingRecorder()
    
    while True:
        print("\n" + "="*40)
        print("MENÚ PRINCIPAL")
        print("="*40)
        print("1. 📝 Registrar agenda")
        print("2. 👥 Registrar participantes")
        print("3. 🎤 Iniciar grabación de sesión")
        print("4. 📊 Generar reportes")
        print("5. 💾 Guardar datos")
        print("6. 📂 Cargar datos")
        print("7. 📋 Ver resumen")
        print("8. 🚪 Salir")
        print("="*40)
        
        choice = input("\nSelecciona una opción (1-8): ").strip()
        
        if choice == '1':
            recorder.register_agenda()
        
        elif choice == '2':
            recorder.register_participants()
        
        elif choice == '3':
            recorder.record_session()
        
        elif choice == '4':
            print("\n" + "="*40)
            print("MENÚ DE REPORTES")
            print("="*40)
            print("1. 📄 Reporte completo")
            print("2. 🔢 Reporte por conteo de palabras")
            print("3. 📊 Reporte de participaciones")
            print("4. ↩️  Volver al menú principal")
            
            report_choice = input("\nSelecciona reporte (1-4): ").strip()
            
            if report_choice == '1':
                recorder.generate_full_report()
            elif report_choice == '2':
                recorder.generate_word_count_report()
            elif report_choice == '3':
                recorder.generate_participation_report()
        
        elif choice == '5':
            filename = input("Nombre del archivo (default: meeting_data.json): ").strip()
            if not filename:
                filename = "meeting_data.json"
            recorder.save_data(filename)
        
        elif choice == '6':
            filename = input("Nombre del archivo (default: meeting_data.json): ").strip()
            if not filename:
                filename = "meeting_data.json"
            recorder.load_data(filename)
        
        elif choice == '7':
            recorder.show_summary()
        
        elif choice == '8':
            print("\n" + "="*40)
            print("¡Gracias por usar el sistema!")
            print("="*40)
            
            if recorder.entries:
                save = input("\n¿Deseas guardar los datos antes de salir? (s/n): ").lower()
                if save == 's':
                    recorder.save_data()
            
            break
        
        else:
            print("❌ Opción inválida. Por favor selecciona 1-8.")
        
        input("\nPresiona Enter para continuar...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Programa interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")