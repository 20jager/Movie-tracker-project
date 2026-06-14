import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton, QVBoxLayout, 
                             QHBoxLayout, QWidget, QLabel, QLineEdit, QListWidget, QFrame,
                             QComboBox, QRadioButton, QButtonGroup, QMenu, QTextEdit, QScrollArea)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QPalette, QFont, QFontDatabase
from structures import MovieBST, movieCache, watchHistory, Movie
from engine import CinemaEngine

class MovieVault(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.bst = MovieBST()
        self.cache = movieCache(sizelimit=5)
        self.history = watchHistory()
        self.engine = CinemaEngine(self.bst, self.cache)
        
        
        self._setup_mock_data()

        self.initUI()

    def _setup_mock_data(self):
        movies = self.engine.loadFromJson('library.json')

    def initUI(self):
        self.setWindowTitle("MovieVault v1.0")
        self.setGeometry(100, 100, 900, 600)

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)

        
        self.left_container = QVBoxLayout()
        
        self.label = QLabel("<h2>MovieVault</h2>")
        self.left_container.addWidget(self.label)
        
        
        self.recommendations_frame = QFrame()
        self.recommendations_frame.setFrameShape(QFrame.StyledPanel)
        self.recommendations_layout = QVBoxLayout(self.recommendations_frame)
        
        self.recommendations_label = QLabel("<b>🌟 Recommended Movies</b>")
        self.recommendations_layout.addWidget(self.recommendations_label)
        
        self.recommendations_list = QListWidget()
        self.recommendations_list.setMaximumHeight(150)
        self.recommendations_list.itemClicked.connect(self.on_recommendation_clicked)
        self.recommendations_layout.addWidget(self.recommendations_list)
        
        self.left_container.addWidget(self.recommendations_frame)

        
        search_filter_layout = QHBoxLayout()
        
        self.search_type_group = QButtonGroup()
        self.title_radio = QRadioButton("Title")
        self.title_radio.setChecked(True)
        self.id_radio = QRadioButton("ID")
        self.search_type_group.addButton(self.title_radio, 0)
        self.search_type_group.addButton(self.id_radio, 1)
        
        search_filter_layout.addWidget(QLabel("Search by:"))
        search_filter_layout.addWidget(self.title_radio)
        search_filter_layout.addWidget(self.id_radio)
        search_filter_layout.addStretch()
        
        self.left_container.addLayout(search_filter_layout)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter Movie Title...")
        self.left_container.addWidget(self.search_input)

        self.search_btn = QPushButton("Search Library")
        self.search_btn.clicked.connect(self.run_search)
        self.left_container.addWidget(self.search_btn)

        self.status_label = QLabel("Status: Idle")
        self.status_label.setStyleSheet("color: gray;")
        self.left_container.addWidget(self.status_label)

        self.movie_display = QFrame()
        self.movie_display.setFrameShape(QFrame.StyledPanel)
        self.display_layout = QVBoxLayout(self.movie_display)
        
        self.movie_info = QTextEdit()
        self.movie_info.setReadOnly(True)
        self.movie_info.setPlainText("Search for a movie to see details")
        self.movie_info.setMaximumHeight(200)
        self.display_layout.addWidget(self.movie_info)
        
        self.watch_btn = QPushButton("Watch Movie")
        self.watch_btn.setEnabled(False)
        self.watch_btn.clicked.connect(self.watch_movie)
        self.display_layout.addWidget(self.watch_btn)
        
        self.left_container.addWidget(self.movie_display)
        
        self.library_frame = QFrame()
        self.library_frame.setFrameShape(QFrame.StyledPanel)
        self.library_layout = QVBoxLayout(self.library_frame)
        
        self.library_label = QLabel("<b>📚 Movie Library</b>")
        self.library_layout.addWidget(self.library_label)
        
        self.library_list = QListWidget()
        self.library_list.setMaximumHeight(200)
        self.library_list.itemClicked.connect(self.on_library_clicked)
        self.library_layout.addWidget(self.library_list)
        
        self.refresh_library_btn = QPushButton("Refresh Library")
        self.refresh_library_btn.clicked.connect(self.refresh_library)
        self.library_layout.addWidget(self.refresh_library_btn)
        
        self.left_container.addWidget(self.library_frame)
        self.main_layout.addLayout(self.left_container, stretch=2)

        self.right_container = QVBoxLayout()
        self.right_container.addWidget(QLabel("<b>Watch History</b>"))
        
        self.history_search_input = QLineEdit()
        self.history_search_input.setPlaceholderText("Search watch history...")
        self.history_search_input.textChanged.connect(self.search_history)
        self.right_container.addWidget(self.history_search_input)
        
        self.history_list = QListWidget()
        self.history_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.history_list.customContextMenuRequested.connect(self.show_history_context_menu)
        self.right_container.addWidget(self.history_list)
        
        self.remove_history_btn = QPushButton("Remove Selected")
        self.remove_history_btn.clicked.connect(self.remove_selected_history)
        self.remove_history_btn.setEnabled(False)
        self.right_container.addWidget(self.remove_history_btn)
        
        self.main_layout.addLayout(self.right_container, stretch=1)

        self.current_found_movie = None
        
        self.refresh_library()
        self.refresh_recommendations()
        self.update_history_ui()
        
        self.history_list.itemSelectionChanged.connect(self.on_history_selection_changed)

    def run_search(self):
        search_term = self.search_input.text()
        search_type = self.search_type_group.checkedId()

        if search_type == 0:  
            self.search_input.setPlaceholderText("Enter Movie Title...")
            movie, status = self.engine.findMovie(search_term)
            if movie and isinstance(movie, list):
                
                if movie:
                    self.current_found_movie = movie[0]  # Take first result for watching
                    result_text = f"<b>Found {len(movie)} results:</b><br><br>"
                    
                    for i, found_movie in enumerate(movie, 1):
                        premium_star = "⭐" if found_movie.isPremium else ""
                        result_text += f"{i}. <b>{found_movie.title}</b> {premium_star}<br>"
                        result_text += f"   Genre: {found_movie.genre} | Score: {found_movie.popularityScore} | ID: {found_movie.movieID}<br><br>"
                    
                    self.movie_info.setHtml(result_text)
                    self.status_label.setText(f"Status: {status} (Click to watch first result)")
                    self.watch_btn.setEnabled(True)
                else:
                    self.movie_info.setPlainText("No movies found.")
                    self.status_label.setText("Status: 404")
                    self.watch_btn.setEnabled(False)
            elif movie:
                self.current_found_movie = movie
                self.movie_info.setText(f"<b>Title:</b> {movie.title}<br><b>Genre:</b> {movie.genre}<br><b>Score:</b> {movie.popularityScore}<br><b>ID:</b> {movie.movieID}")
                self.status_label.setText(f"Status: {status}")
                self.watch_btn.setEnabled(True)
            else:
                self.movie_info.setText("Movie not found in Library.")
                self.status_label.setText("Status: 404")
                self.watch_btn.setEnabled(False)
        else:  
            self.search_input.setPlaceholderText("Enter Movie ID...")
            try:
                movie_id = int(search_term)
                movie, status = self.engine.findMovieById(movie_id)
                if movie:
                    self.current_found_movie = movie
                    self.movie_info.setText(f"<b>Title:</b> {movie.title}<br><b>Genre:</b> {movie.genre}<br><b>Score:</b> {movie.popularityScore}<br><b>ID:</b> {movie.movieID}")
                    self.status_label.setText(f"Status: {status}")
                    self.watch_btn.setEnabled(True)
                else:
                    self.movie_info.setText("Movie not found in Library.")
                    self.status_label.setText("Status: 404")
                    self.watch_btn.setEnabled(False)
            except ValueError:
                self.movie_info.setText("Please enter a valid numeric ID.")
                self.status_label.setText("Status: Invalid Input")
                self.watch_btn.setEnabled(False)

    def watch_movie(self):
        if self.current_found_movie:
            self.history.addHistory(self.current_found_movie)
            self.update_history_ui()
            self.status_label.setText(f"Streaming: {self.current_found_movie.title}...")

    def update_history_ui(self):
        self.history_list.clear()
        
        curr = self.history.head
        while curr:
            item = self.history_list.addItem(curr.title)
            self.history_list.item(self.history_list.count() - 1).setData(Qt.UserRole, curr)
            curr = curr.next
    
    def search_history(self):
        search_term = self.history_search_input.text()
        self.history_list.clear()
        
        if search_term:
            results = self.history.searchHistory(search_term)
            for movie in results:
                item = self.history_list.addItem(movie.title)
                self.history_list.item(self.history_list.count() - 1).setData(Qt.UserRole, movie)
        else:
            self.update_history_ui()
    
    def show_history_context_menu(self, position):
        item = self.history_list.itemAt(position)
        if item:
            menu = QMenu()
            remove_action = menu.addAction("Remove from History")
            remove_action.triggered.connect(lambda: self.remove_history_item(item))
            menu.exec_(self.history_list.mapToGlobal(position))
    
    def remove_history_item(self, item):
        movie = item.data(Qt.UserRole)
        if movie:
            self.history.removeFromHistory(movie)
            self.update_history_ui()
            self.status_label.setText(f"Removed '{movie.title}' from history")
    
    def remove_selected_history(self):
        current_item = self.history_list.currentItem()
        if current_item:
            self.remove_history_item(current_item)
    
    def on_history_selection_changed(self):
        has_selection = bool(self.history_list.currentItem())
        self.remove_history_btn.setEnabled(has_selection)
    
    def refresh_library(self):
        self.library_list.clear()
        
        self.engine.loadFromJson('movies.json')
        
        all_movies = self.engine.getAllMovies()
        
        if all_movies:
            sorted_movies = sorted(all_movies, key=lambda x: x.title)
            for movie in sorted_movies:
                premium_star = "⭐" if movie.isPremium else ""
                item_text = f"{movie.title} {premium_star} (ID: {movie.movieID}, Score: {movie.popularityScore})"
                item = self.library_list.addItem(item_text)
                self.library_list.item(self.library_list.count() - 1).setData(Qt.UserRole, movie)
        else:
            self.library_list.addItem("No movies in library")
        
        self.status_label.setText("Library refreshed from JSON file")
    
    def refresh_recommendations(self):
        self.recommendations_list.clear()
        recommendations = self.engine.getRecommendations(limit=5)
        
        if recommendations:
            for i, movie in enumerate(recommendations, 1):
                premium_star = "⭐" if movie.isPremium else ""
                item_text = f"{i}. {movie.title} {premium_star} (Score: {movie.popularityScore})"
                item = self.recommendations_list.addItem(item_text)
                self.recommendations_list.item(self.recommendations_list.count() - 1).setData(Qt.UserRole, movie)
        else:
            self.recommendations_list.addItem("No recommendations available")
    
    def on_recommendation_clicked(self, item):
        movie = item.data(Qt.UserRole)
        if movie:
            self.current_found_movie = movie
            self.movie_info.setHtml(f"<b>Title:</b> {movie.title}<br><b>Genre:</b> {movie.genre}<br><b>Score:</b> {movie.popularityScore}<br><b>ID:</b> {movie.movieID}<br><b>Duration:</b> {movie.duration}")
            self.status_label.setText(f"Selected: {movie.title}")
            self.watch_btn.setEnabled(True)
    
    def on_library_clicked(self, item):
        movie = item.data(Qt.UserRole)
        if movie:
            self.current_found_movie = movie
            self.movie_info.setHtml(f"<b>Title:</b> {movie.title}<br><b>Genre:</b> {movie.genre}<br><b>Score:</b> {movie.popularityScore}<br><b>ID:</b> {movie.movieID}<br><b>Duration:</b> {movie.duration}")
            self.status_label.setText(f"Selected: {movie.title}")
            self.watch_btn.setEnabled(True)
    
    def on_history_clicked(self, item):
        movie = item.data(Qt.UserRole)
        if movie:
            self.current_found_movie = movie
            self.movie_info.setHtml(f"<b>Title:</b> {movie.title}<br><b>Genre:</b> {movie.genre}<br><b>Score:</b> {movie.popularityScore}<br><b>ID:</b> {movie.movieID}<br><b>Duration:</b> {movie.duration}")
            self.status_label.setText(f"Selected from History: {movie.title}")
            self.watch_btn.setEnabled(True)
    
    def watch_movie(self):
        if self.current_found_movie:
            self.history.addHistory(self.current_found_movie)
            self.update_history_ui()
            self.refresh_recommendations()  
            self.status_label.setText(f"Streaming: {self.current_found_movie.title}...")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    app.setStyle("Fusion")
    
    # Dark mode palette
    dark_palette = QPalette()
    dark_palette.setColor(QPalette.Window, QColor(53, 53, 53))
    dark_palette.setColor(QPalette.WindowText, Qt.white)
    dark_palette.setColor(QPalette.Base, QColor(25, 25, 25))
    dark_palette.setColor(QPalette.AlternateBase, QColor(53, 53, 53))
    dark_palette.setColor(QPalette.ToolTipBase, Qt.white)
    dark_palette.setColor(QPalette.ToolTipText, Qt.white)
    dark_palette.setColor(QPalette.Text, Qt.white)
    dark_palette.setColor(QPalette.Button, QColor(53, 53, 53))
    dark_palette.setColor(QPalette.ButtonText, Qt.white)
    dark_palette.setColor(QPalette.BrightText, Qt.red)
    dark_palette.setColor(QPalette.Link, QColor(42, 130, 218))
    dark_palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
    dark_palette.setColor(QPalette.HighlightedText, Qt.black)
    app.setPalette(dark_palette)
    
    
    font = QFont('Segoe UI', 11)
    font.setStyleHint(QFont.SansSerif)
    app.setFont(font)
    
    window = MovieVault()
    window.show()
    sys.exit(app.exec_())