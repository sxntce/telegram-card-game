# NFT интеграция для карточек
import json
import logging
from typing import Dict, Optional, List
from web3 import Web3
from eth_account import Account
import os
from config import NFT_CONTRACT_ADDRESS, NFT_NETWORK, NFT_PRIVATE_KEY

logger = logging.getLogger(__name__)

class NFTManager:
    """Менеджер NFT для карточек"""
    
    def __init__(self):
        self.contract_address = NFT_CONTRACT_ADDRESS
        self.network = NFT_NETWORK
        self.private_key = NFT_PRIVATE_KEY
        self.w3 = None
        self.contract = None
        
        # RPC endpoints для разных сетей
        self.rpc_urls = {
            'ethereum': 'https://mainnet.infura.io/v3/YOUR_INFURA_KEY',
            'polygon': 'https://polygon-rpc.com',
            'bsc': 'https://bsc-dataseed.binance.org/',
            'testnet': 'https://goerli.infura.io/v3/YOUR_INFURA_KEY'
        }
        
        self._initialize_web3()
    
    def _initialize_web3(self):
        """Инициализация Web3"""
        try:
            if not self.contract_address or not self.private_key:
                logger.warning("NFT credentials not set. NFT functionality disabled.")
                return
            
            # Подключаемся к сети
            rpc_url = self.rpc_urls.get(self.network, self.rpc_urls['testnet'])
            self.w3 = Web3(Web3.HTTPProvider(rpc_url))
            
            if not self.w3.is_connected():
                logger.error(f"Failed to connect to {self.network} network")
                return
            
            # Загружаем ABI контракта (упрощенная версия ERC-721)
            self.contract_abi = self._get_contract_abi()
            
            # Создаем экземпляр контракта
            self.contract = self.w3.eth.contract(
                address=self.contract_address,
                abi=self.contract_abi
            )
            
            logger.info(f"Connected to {self.network} network")
            
        except Exception as e:
            logger.error(f"Failed to initialize Web3: {e}")
    
    def _get_contract_abi(self) -> List[Dict]:
        """Получение ABI контракта"""
        # Упрощенный ABI для ERC-721
        return [
            {
                "inputs": [{"internalType": "address", "name": "to", "type": "address"}],
                "name": "mint",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "nonpayable",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "tokenId", "type": "uint256"}],
                "name": "ownerOf",
                "outputs": [{"internalType": "address", "name": "", "type": "address"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "uint256", "name": "tokenId", "type": "uint256"}],
                "name": "tokenURI",
                "outputs": [{"internalType": "string", "name": "", "type": "string"}],
                "stateMutability": "view",
                "type": "function"
            },
            {
                "inputs": [{"internalType": "address", "name": "owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
                "stateMutability": "view",
                "type": "function"
            }
        ]
    
    def mint_card_nft(self, user_address: str, card_data: Dict) -> Optional[str]:
        """Создание NFT для карточки"""
        if not self.contract or not self.w3:
            logger.warning("NFT contract not initialized")
            return None
        
        try:
            # Получаем аккаунт из приватного ключа
            account = Account.from_key(self.private_key)
            
            # Подготавливаем данные для минтинга
            token_uri = self._create_token_uri(card_data)
            
            # Создаем транзакцию
            transaction = self.contract.functions.mint(user_address).build_transaction({
                'from': account.address,
                'gas': 200000,
                'gasPrice': self.w3.eth.gas_price,
                'nonce': self.w3.eth.get_transaction_count(account.address)
            })
            
            # Подписываем транзакцию
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
            
            # Отправляем транзакцию
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            # Ждем подтверждения
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            if receipt.status == 1:
                # Получаем token ID из события
                token_id = self._extract_token_id_from_receipt(receipt)
                logger.info(f"NFT minted successfully: Token ID {token_id}")
                return str(token_id)
            else:
                logger.error("Transaction failed")
                return None
                
        except Exception as e:
            logger.error(f"Failed to mint NFT: {e}")
            return None
    
    def _create_token_uri(self, card_data: Dict) -> str:
        """Создание URI метаданных для токена"""
        metadata = {
            "name": card_data['name'],
            "description": card_data['description'],
            "image": card_data.get('image_url', ''),
            "attributes": [
                {
                    "trait_type": "Card Type",
                    "value": card_data['card_type']
                },
                {
                    "trait_type": "Rarity",
                    "value": card_data['rarity']
                },
                {
                    "trait_type": "Mana Cost",
                    "value": card_data['mana_cost']
                },
                {
                    "trait_type": "Attack",
                    "value": card_data['attack']
                },
                {
                    "trait_type": "Health",
                    "value": card_data['health']
                }
            ]
        }
        
        # В реальном проекте здесь бы загружали метаданные на IPFS
        # Пока возвращаем JSON как строку
        return json.dumps(metadata)
    
    def _extract_token_id_from_receipt(self, receipt) -> int:
        """Извлечение token ID из receipt транзакции"""
        # Упрощенная реализация - в реальности нужно парсить события
        return receipt.blockNumber * 1000 + receipt.transactionIndex
    
    def get_nft_owner(self, token_id: int) -> Optional[str]:
        """Получение владельца NFT"""
        if not self.contract:
            return None
        
        try:
            owner = self.contract.functions.ownerOf(token_id).call()
            return owner
        except Exception as e:
            logger.error(f"Failed to get NFT owner: {e}")
            return None
    
    def get_nft_metadata(self, token_id: int) -> Optional[Dict]:
        """Получение метаданных NFT"""
        if not self.contract:
            return None
        
        try:
            token_uri = self.contract.functions.tokenURI(token_id).call()
            # В реальности здесь бы загружали с IPFS
            return {"token_uri": token_uri}
        except Exception as e:
            logger.error(f"Failed to get NFT metadata: {e}")
            return None
    
    def get_user_nfts(self, user_address: str) -> List[int]:
        """Получение всех NFT пользователя"""
        if not self.contract:
            return []
        
        try:
            balance = self.contract.functions.balanceOf(user_address).call()
            # Упрощенная реализация - в реальности нужно получать все токены
            return list(range(1, balance + 1))
        except Exception as e:
            logger.error(f"Failed to get user NFTs: {e}")
            return []
    
    def transfer_nft(self, from_address: str, to_address: str, token_id: int) -> bool:
        """Передача NFT другому пользователю"""
        if not self.contract or not self.w3:
            return False
        
        try:
            account = Account.from_key(self.private_key)
            
            # Создаем транзакцию передачи
            transaction = self.contract.functions.transferFrom(
                from_address, to_address, token_id
            ).build_transaction({
                'from': account.address,
                'gas': 100000,
                'gasPrice': self.w3.eth.gas_price,
                'nonce': self.w3.eth.get_transaction_count(account.address)
            })
            
            # Подписываем и отправляем
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            # Ждем подтверждения
            receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            
            return receipt.status == 1
            
        except Exception as e:
            logger.error(f"Failed to transfer NFT: {e}")
            return False

# Глобальный экземпляр NFT менеджера
nft_manager = NFTManager()

def mint_card_as_nft(user_address: str, card_data: Dict) -> Optional[str]:
    """Создание NFT для карточки"""
    return nft_manager.mint_card_nft(user_address, card_data)

def get_nft_owner(token_id: int) -> Optional[str]:
    """Получение владельца NFT"""
    return nft_manager.get_nft_owner(token_id)

def transfer_nft(from_address: str, to_address: str, token_id: int) -> bool:
    """Передача NFT"""
    return nft_manager.transfer_nft(from_address, to_address, token_id)
