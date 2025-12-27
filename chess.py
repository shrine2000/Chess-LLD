import abc
from enum import Enum

class Color(Enum):
    WHITE = 1
    BLACK = 2

class InvalidMoveException(Exception):
    def __init__(self, message):
        super().__init__(message)

class Cell:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.piece = None

    def isOccupied(self):
        return self.piece is not None

    def getPiece(self):
        return self.piece

    def setPiece(self, piece):
        self.piece = piece

    def getRow(self):
        return self.row

    def getCol(self):
        return self.col

class Piece(abc.ABC):
    def __init__(self, color):
        self.color = color

    @abc.abstractmethod
    def canMove(self, board, start_cell, end_cell):
        pass

    def getColor(self):
        return self.color

    def __str__(self):
        return self.symbol

class King(Piece):
    def __init__(self, color):
        super().__init__(color)
        self.symbol = "♔" if color == Color.WHITE else "♚"

    def canMove(self, board, start, end):
        row_diff = abs(start.getRow() - end.getRow())
        col_diff = abs(start.getCol() - end.getCol())
        if row_diff <= 1 and col_diff <= 1:
            target = end.getPiece()
            return target is None or target.getColor() != self.color
        return False

class Queen(Piece):
    def __init__(self, color):
        super().__init__(color)
        self.symbol = "♕" if color == Color.WHITE else "♛"

    def canMove(self, board, start, end):
        sr, sc = start.getRow(), start.getCol()
        er, ec = end.getRow(), end.getCol()
        row_diff = abs(sr - er)
        col_diff = abs(sc - ec)
        if (row_diff == col_diff or sr == er or sc == ec):
            if board.isPathClear(sr, sc, er, ec):
                target = end.getPiece()
                return target is None or target.getColor() != self.color
        return False

class Rook(Piece):
    def __init__(self, color):
        super().__init__(color)
        self.symbol = "♖" if color == Color.WHITE else "♜"

    def canMove(self, board, start, end):
        sr, sc = start.getRow(), start.getCol()
        er, ec = end.getRow(), end.getCol()
        if sr == er or sc == ec:
            if board.isPathClear(sr, sc, er, ec):
                target = end.getPiece()
                return target is None or target.getColor() != self.color
        return False

class Bishop(Piece):
    def __init__(self, color):
        super().__init__(color)
        self.symbol = "♗" if color == Color.WHITE else "♝"

    def canMove(self, board, start, end):
        sr, sc = start.getRow(), start.getCol()
        er, ec = end.getRow(), end.getCol()
        if abs(sr - er) == abs(sc - ec):
            if board.isPathClear(sr, sc, er, ec):
                target = end.getPiece()
                return target is None or target.getColor() != self.color
        return False

class Knight(Piece):
    def __init__(self, color):
        super().__init__(color)
        self.symbol = "♘" if color == Color.WHITE else "♞"

    def canMove(self, board, start, end):
        row_diff = abs(start.getRow() - end.getRow())
        col_diff = abs(start.getCol() - end.getCol())
        if (row_diff == 2 and col_diff == 1) or (row_diff == 1 and col_diff == 2):
            target = end.getPiece()
            return target is None or target.getColor() != self.color
        return False

class Pawn(Piece):
    def __init__(self, color):
        super().__init__(color)
        self.symbol = "♙" if color == Color.WHITE else "♟"

    def canMove(self, board, start, end):
        sr, sc = start.getRow(), start.getCol()
        er, ec = end.getRow(), end.getCol()
        direction = -1 if self.color == Color.WHITE else 1
        start_row = 6 if self.color == Color.WHITE else 1
        
        if sc == ec:
            if er == sr + direction:
                return not end.isOccupied()
            if sr == start_row and er == sr + 2 * direction:
                return not board.getCell(sr + direction, sc).isOccupied() and not end.isOccupied()
        elif abs(sc - ec) == 1 and er == sr + direction:
            return end.isOccupied() and end.getPiece().getColor() != self.color
        return False

class Move:
    def __init__(self, start, end):
        self.start = start
        self.end = end

    def getStart(self):
        return self.start

    def getEnd(self):
        return self.end

class Board:
    def __init__(self):
        self.board = [[Cell(r, c) for c in range(8)] for r in range(8)]
        self.setupBoard()

    def setupBoard(self):
        for c in range(8):
            self.board[1][c].setPiece(Pawn(Color.BLACK))
            self.board[6][c].setPiece(Pawn(Color.WHITE))
        
        order = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
        for c, cls in enumerate(order):
            self.board[0][c].setPiece(cls(Color.BLACK))
            self.board[7][c].setPiece(cls(Color.WHITE))

    def getCell(self, row, col):
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        return None

    def getPiece(self, row, col):
        cell = self.getCell(row, col)
        return cell.getPiece() if cell else None

    def setPiece(self, row, col, piece):
        cell = self.getCell(row, col)
        if cell: cell.setPiece(piece)

    def movePiece(self, move):
        start, end = move.getStart(), move.getEnd()
        piece = start.getPiece()
        
        if not piece or not piece.canMove(self, start, end):
            return False
            
        target = end.getPiece()
        end.setPiece(piece)
        start.setPiece(None)
        
        if self.isCheck(piece.getColor()):
            start.setPiece(piece)
            end.setPiece(target)
            return False
            
        if isinstance(piece, Pawn) and (end.getRow() == 0 or end.getRow() == 7):
            end.setPiece(Queen(piece.getColor()))
            
        return True

    def isPathClear(self, sr, sc, er, ec):
        rs = 0 if sr == er else (1 if er > sr else -1)
        cs = 0 if sc == ec else (1 if ec > sc else -1)
        curr_r, curr_c = sr + rs, sc + cs
        while curr_r != er or curr_c != ec:
            if self.board[curr_r][curr_c].isOccupied(): return False
            curr_r += rs
            curr_c += cs
        return True

    def findKing(self, color):
        for r in range(8):
            for c in range(8):
                p = self.board[r][c].getPiece()
                if isinstance(p, King) and p.getColor() == color: return self.board[r][c]
        return None

    def isCheck(self, color):
        k_cell = self.findKing(color)
        if not k_cell: return False
        for r in range(8):
            for c in range(8):
                p = self.board[r][c].getPiece()
                if p and p.getColor() != color:
                    if p.canMove(self, self.board[r][c], k_cell): return True
        return False

    def isCheckmate(self, color):
        if not self.isCheck(color): return False
        return self.hasNoLegalMoves(color)

    def isStalemate(self, color):
        if self.isCheck(color): return False
        return self.hasNoLegalMoves(color)

    def hasNoLegalMoves(self, color):
        for r in range(8):
            for c in range(8):
                start = self.board[r][c]
                p = start.getPiece()
                if p and p.getColor() == color:
                    for tr in range(8):
                        for tc in range(8):
                            end = self.board[tr][tc]
                            target = end.getPiece()
                            if p.canMove(self, start, end):
                                end.setPiece(p)
                                start.setPiece(None)
                                check = self.isCheck(color)
                                start.setPiece(p)
                                end.setPiece(target)
                                if not check: return False
        return True

class Player:
    def __init__(self, name, color):
        self.name = name
        self.color = color

    def getColor(self):
        return self.color

    def getName(self):
        return self.name

class ChessGame:
    def __init__(self):
        self.board = Board()
        self.whitePlayer = None
        self.blackPlayer = None
        self.currentPlayer = None

    def setPlayers(self, whiteName, blackName):
        self.whitePlayer = Player(whiteName, Color.WHITE)
        self.blackPlayer = Player(blackName, Color.BLACK)
        self.currentPlayer = self.whitePlayer

    def start(self):
        while not self.isGameOver():
            self.displayBoard()
            try:
                move = self.getPlayerMove(self.currentPlayer)
                if not self.board.movePiece(move):
                    raise InvalidMoveException("Illegal move!")
                self.switchTurn()
            except InvalidMoveException as e:
                print(f"\033[1;31m{e}\033[0m")
            except Exception:
                print("\033[1;31mInvalid format!\033[0m")
        self.displayResult()

    def switchTurn(self):
        self.currentPlayer = self.blackPlayer if self.currentPlayer == self.whitePlayer else self.whitePlayer

    def isGameOver(self):
        c = self.currentPlayer.getColor()
        return self.board.isCheckmate(c) or self.board.isStalemate(c)

    def getPlayerMove(self, player):
        inp = input(f"\033[1;37m{player.getName()} ({player.getColor().name})\033[0m move (e.g. e2 e4): ").strip().lower()
        s, e = inp.split()
        start = self.board.getCell(8-int(s[1]), ord(s[0])-ord('a'))
        end = self.board.getCell(8-int(e[1]), ord(e[0])-ord('a'))
        if not start or not end: raise InvalidMoveException("Out of bounds!")
        if start.getPiece() and start.getPiece().getColor() != player.getColor():
            raise InvalidMoveException("Not your piece!")
        return Move(start, end)

    def displayBoard(self):
        print("\n    a b c d e f g h")
        print("  +-----------------+")
        for r in range(8):
            line = f"{8-r} | "
            for c in range(8):
                p = self.board.getPiece(r, c)
                if p: line += f"{p} "
                else: line += ". " if (r+c)%2==0 else "  "
            print(f"{line}| {8-r}")
        print("  +-----------------+")
        print("    a b c d e f g h\n")

    def displayResult(self):
        self.displayBoard()
        c = self.currentPlayer.getColor()
        if self.board.isCheckmate(c):
            winner = self.whitePlayer if c == Color.BLACK else self.blackPlayer
            print(f"\033[1;32mCHECKMATE! {winner.getName()} wins!\033[0m")
        else:
            print("\033[1;34mSTALEMATE! It's a draw.\033[0m")

if __name__ == "__main__":
    game = ChessGame()
    game.setPlayers("Player 1", "Player 2")
    game.start()
