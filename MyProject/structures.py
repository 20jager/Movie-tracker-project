from collections import deque


class Movie:
    def __init__(self, movieID, title, popularityScore, isPremium, genre, duration):
        self.movieID = movieID
        self.title = title
        self.popularityScore = popularityScore
        self.isPremium = isPremium

        self.genre = genre
        self.duration = duration

        #next and prev pointers for doubly linked list
        self.next = None
        self.prev = None

        #left and right pointers for BST
        self.left = None
        self.right = None


class MovieBST:
    def __init__(self, root=None):
        self.root = root
    
    #Time complexity O(log n)
    #Space complexity O(log n)
    def insertNode(self, root, movie):
        if root is None:
            return movie
    
        if movie.movieID < root.movieID:
            root.left = self.insertNode(root.left, movie)

        elif movie.movieID > root.movieID:
            root.right = self.insertNode(root.right, movie)

        return root
    
    #Time complexity O(log n)
    #Space complexity O(log n)
    def getMin(self, root):
        if not root.left:
            return root

        return self.getMin(root.left)
    
    #Time complexity O(log n)
    #Space complexity O(log n)
    def removeNode(self, root, target):
        if not root:
            return
        
        if target < root.movieID:
            root.left = self.removeNode(root.left, target)

        elif target > root.movieID:
            root.right = self.removeNode(root.right, target)
            
        else:
            if not root.left:
                return root.right
            
            elif not root.right:
                return root.left
            
            else:
                temp = self.getMin(root.right)
                root.movieID = temp.movieID
                root.title = temp.title
                root.popularityScore = temp.popularityScore
                root.isPremium = temp.isPremium
                root.genre = temp.genre
                root.duration = temp.duration
                root.right = self.removeNode(root.right, temp.movieID)

    #Time complexity O(n)
    #Space complexity O(n)
    def levelOrder(self):
        if not self.root:
            return 
        
        dq = deque([self.root])
        while dq:
            node = dq.popleft()

            print(node.movieID)

            if node.left:
                dq.append(node.left)

            if node.right:
                dq.append(node.right)

    #Time complexity O(log n)
    #Space complexity O(log n)
    def searchById(self, root, target):
        if not root:
            return
        
        if target < root.movieID:
            return self.searchById(root.left, target)
        
        elif target > root.movieID:
            return self.searchById(root.right, target)

        else:
            return root
    
    #Time complexity O(n)
    #Space complexity O(n)
    def searchByTitleSubString(self, root, search_term):
        results = []
        if root is None:
            return results

        if search_term.lower() in root.title.lower():
            results.append(root)

        results.extend(self.searchByTitleSubString(root.left, search_term))
        results.extend(self.searchByTitleSubString(root.right, search_term))
        
        return results
    
    #Time complexity O(log n)
    #Space complexity O(log n)
    def getAllMovies(self, root):
        movies = []
        if root is None:
            return movies
        
        movies.append(root)
        movies.extend(self.getAllMovies(root.left))
        movies.extend(self.getAllMovies(root.right))
        
        return movies


class watchHistory:
    def __init__(self):
        self.head = None
        self.tail = None

    #Time complexity O(1)
    #Space complexity O(1)
    def addHistory(self, movie):
        if not self.head:
            self.head = movie
            self.tail = movie
            movie.next = None
            movie.prev = None
        
        else:
            movie.next = self.head
            self.head.prev = movie
            self.head = movie
            movie.prev = None
    
    #Time complexity O(n)
    #Space complexity O(1)
    def removeFromHistory(self, movie):
        if not self.head:
            return False
        
        current = self.head
        while current:
            if current.movieID == movie.movieID and current.title == movie.title:
                # Remove node from doubly linked list
                if current.prev:
                    current.prev.next = current.next
                else:
                    # Removing head
                    self.head = current.next
                
                if current.next:
                    current.next.prev = current.prev
                else:
                    # Removing tail
                    self.tail = current.prev
                
                return True
            current = current.next
        return False

    #Time complexity O(n)
    #Space complexity O(n)
    def allHistory(self):
        current = self.head
        history = []
        while current:
            history.append(current)
            current = current.next
        return history
    
    #Time complexity O(n)
    #Space complexity O(n)
    def searchHistory(self, title):
        results = []
        current = self.head
        while current:
            if title.lower() in current.title.lower():
                results.append(current)
            current = current.next
        return results 


class streamQueue:
    def __init__(self):
        self.request_queue = deque()

    #Time complexity O(n * log n)
    #Space complexity O(n)
    def addRequest(self, movie):
        priority = 1 if movie.isPremium else 2
        self.request_queue.append((priority, movie))

        self.request_queue = deque(sorted(self.request_queue, key=lambda x: x[0]))
        
        print(f"{movie.title} is added to buffer")

    #Time complexity O(1)
    #Space complexity O(1)
    def processNext(self):
        if self.request_queue:
            priority, movie = self.request_queue.popleft()
            return movie
        return None

class movieCache:
    def __init__(self, sizelimit=5):
        self.cache = {}
        self.sizelimit = sizelimit
    
    #Time complexity O(n)
    #Space complexity O(1)
    def getFromCache(self, title):
        title = title.lower()
        if title in self.cache:
            return self.cache[title]
        return False
    
    #Time complexity O(1)
    #Space complexity O(1)
    def addToCache(self, movie):
        if len(self.cache) >= self.sizelimit:
            self.cache.pop(next(iter(self.cache)))
        self.cache[movie.title.lower()] = movie