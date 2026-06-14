import json
from structures import MovieBST, movieCache, watchHistory, Movie


class CinemaEngine:
    def __init__(self, bst, cache):
        self.bst = bst
        self.cache = cache

    def loadFromJson(self, file_path):
            try:
                with open(file_path, 'r') as file:
                    moviesdata = json.load(file)
                    for m in moviesdata:
                        newMovie = Movie(m['id'], m['title'], m['score'], m['premium'], m['genre'], m['duration'])
                        self.bst.root = self.bst.insertNode(self.bst.root, newMovie)
                        self.cache.addToCache(newMovie)

            except FileNotFoundError:
                print("No database found. Starting with empty library.")
        
    def findMovie(self, title):
        result = self.cache.getFromCache(title)
        if result:
            return result, "Found in Cache"
        
        result = self.bst.searchByTitleSubString(root=self.bst.root, search_term=title)
        if result:
            for movie in result:
                self.cache.addToCache(movie)
            return result, "Found in BST"
        
        return None, "Not Found"
    
    def findMovieById(self, movie_id):
        result = self.bst.searchById(self.bst.root, movie_id)
        if result:
            self.cache.addToCache(result)
            return result, "Found in BST"
        return None, "Not Found"
    
    def getAllMovies(self):
        return self.bst.getAllMovies(self.bst.root)
    
    def getRecommendations(self, limit=5):
        all_movies = self.getAllMovies()
        sorted_movies = sorted(all_movies, key=lambda x: (x.popularityScore, x.isPremium), reverse=True)
        return sorted_movies[:limit]