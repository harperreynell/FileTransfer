from paramiko import SSHClient
from scp import SCPClient
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel, QHBoxLayout, QVBoxLayout,
    QLineEdit, QFileDialog, QListWidget
)
from pathlib import Path
import sys, os

class Connector(QWidget):
    def __init__(self):
        super().__init__()
        
        self.layout = QVBoxLayout()
        self.show_pass = False
        
        self.IPLayout = QHBoxLayout()
        self.ipLabel = QLabel('IP address: ')
        self.ip = QLineEdit()
        self.IPLayout.addWidget(self.ipLabel)
        self.IPLayout.addWidget(self.ip)
        
        self.portLayout = QHBoxLayout()
        self.portLabel = QLabel('Port: ')
        self.port = QLineEdit('22')
        self.portLayout.addWidget(self.portLabel)
        self.portLayout.addWidget(self.port)
        
        self.usernameLayout = QHBoxLayout()
        self.usernameLabel = QLabel('Username: ')
        self.username = QLineEdit()
        self.usernameLayout.addWidget(self.usernameLabel)
        self.usernameLayout.addWidget(self.username)
        
        self.passwordLayout = QHBoxLayout()
        self.passwordLabel = QLabel('Password: ')
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        self.showButton = QPushButton('Show password')
        self.showButton.clicked.connect(self.show_password)
        self.passwordLayout.addWidget(self.passwordLabel)
        self.passwordLayout.addWidget(self.password)
        self.passwordLayout.addWidget(self.showButton)
        
        self.layout.addLayout(self.IPLayout)
        self.layout.addLayout(self.portLayout)
        self.layout.addLayout(self.usernameLayout)
        self.layout.addLayout(self.passwordLayout)
        self.setLayout(self.layout)
        
    def show_password(self):
        if self.show_pass:
            self.password.setEchoMode(QLineEdit.Password)
            self.showButton.setText('Show password')
        else:
            self.password.setEchoMode(QLineEdit.Normal)
            self.showButton.setText('Hide password')
        self.show_pass = not self.show_pass
        self.setLayout(self.layout)

class Copier(QWidget):
    def __init__(self, transport):
        super().__init__()
        
        self.transport = transport
        
        self.filePaths = []
        self.statusLabel = QLabel()
        self.statusLabel.setHidden(True)
        
        self.layout = QVBoxLayout()
        self.chooseLayout = QHBoxLayout()
        self.filesLayout = QVBoxLayout()
        self.filesLayout.addWidget(QLabel('Chosen files:'))
        
        self.destinationLayout = QHBoxLayout()
        self.destinationLabel = QLabel("Destination on the server: ")
        self.destination = QLineEdit()
        self.transferButton = QPushButton('Transfer files')
        self.transferButton.clicked.connect(self.transfer)
        self.destinationLayout.addWidget(self.destinationLabel)
        self.destinationLayout.addWidget(self.destination)
        self.destinationLayout.addWidget(self.transferButton)
        
        self.chooseFileButton = QPushButton('Choose File')
        self.chooseFileButton.clicked.connect(self.choose)
        self.chooseFileLabel = QLabel()
        self.chooseLayout.addWidget(self.chooseFileButton, stretch=1)
        self.chooseLayout.addWidget(self.chooseFileLabel)
        
        self.layout.addLayout(self.chooseLayout)
        self.layout.addLayout(self.filesLayout)
        self.layout.addLayout(self.destinationLayout)
        self.layout.addWidget(self.statusLabel)
        self.setLayout(self.layout)
                
    def choose(self):
        dialog = QFileDialog(self)
        dialog.setFileMode(QFileDialog.FileMode.ExistingFiles)
        dialog.setViewMode(QFileDialog.ViewMode.List)
        if dialog.exec():
            filenames = dialog.selectedFiles()
            if filenames:
                self.filePaths.append(filenames)
                for f in filenames:
                    self.filesLayout.addWidget(QLabel(f))
        
    def transfer(self):
        try:
            self.statusLabel.setHidden(False)
            self.statusLabel.setText("Sending files...")
            QApplication.processEvents()
            scp = SCPClient(self.transport)
            for filepath in self.filePaths:
                scp.put(filepath, recursive=True, remote_path=self.destination.text())

            scp.close()
            self.statusLabel.setText("Files sent successfully")
        except Exception as e:
            self.statusLabel.setText("Failed to send files to the server: " + e)
        
class MainWindow(QWidget):
    def __init__(self):
        super().__init__()     
           
        self.connectWindow = Connector()
        
        self.statusLabel = QLabel()
        self.statusLabel.setHidden(True)
        self.connectButton = QPushButton('Connect')
        self.connectButton.clicked.connect(self.connect)

        self.layout = QVBoxLayout()
        self.layout.addWidget(self.connectWindow)
        self.layout.addWidget(self.connectButton)
        self.layout.addWidget(self.statusLabel)
        self.setLayout(self.layout)
      
    def connect(self):
        self.statusLabel.setHidden(False)
        self.statusLabel.setText('Connecting...')
        QApplication.processEvents()
        try:
            ip = self.connectWindow.ip.text()
        except Exception as e:
            self.statusLabel.setText('Incorrect ip addr format')
            return
        try:
            port = self.connectWindow.port.text()
        except Exception as e:
            self.statusLabel.setText('Incorrect port format')
            return   
        try:
            username = self.connectWindow.username.text()
        except Exception as e:
            self.statusLabel.setText('Incorrect username format')
            return
        try:
            password = self.connectWindow.password.text()
        except Exception as e:
            self.statusLabel.setText('Incorrect password format')
            return
            
        try:
            client = SSHClient()
            client.load_system_host_keys()

            client.connect(ip, username=username, password=password)
            
            ssh = client
            try:
                self.transport = ssh.get_transport()
                
                self.copier = Copier(self.transport)
                self.layout.replaceWidget(self.connectWindow, self.copier)
                self.setWindowTitle("File transferer")
                self.adjustSize()
                self.resize(700, self.height())
                self.connectWindow.setParent(None)
                self.connectButton.deleteLater()
                self.connectWindow.deleteLater()
                self.statusLabel.deleteLater()
            except Exception as e:
                print(e)
        except Exception as e:
            self.statusLabel.setText('Failed connecting to the host, check creds')
            return

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
