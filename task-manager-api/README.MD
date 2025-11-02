# Simple Task Manager API

## 概要 (Overview)

本プロジェクトは、AWS上にデプロイされるシンプルなタスク管理用のRESTful APIです。
タスクの作成、一覧表示、詳細取得、更新、削除（CRUD操作）を基本的な機能として提供します。
主に、サーバーレスアーキテクチャの学習・実証を目的としています。

## 設計意図 (Design Intent)

### 1. サーバーレス構成の採用
開発・運用コストの最適化とスケーラビリティの確保のため、サーバーレスアーキテクチャを採用しました。

### 2. Chaliceの利用
PythonによるAWS Lambda開発の複雑さを軽減し、ルーティングやIAMロールの設定を自動化するため、Chaliceフレームワークを採用しました。これにより、アプリケーションロジックに集中し、迅速なデプロイを実現しています。

### 3. データストアとしてのDynamoDB
タスクデータの永続化には、完全マネージド型でスケーラブルなNoSQLデータベースであるDynamoDBを採用しました。シンプルなタスクデータに最適であり、API Gateway + Lambdaとの相性が良いです。

## 使用技術 (Technology Stack)

| カテゴリ | 技術名 | バージョン | 役割 |
| :--- | :--- | :--- | :--- |
| **言語** | Python | 3.x | APIロジックの実装 |
| **フレームワーク** | Chalice | 最新版 | LambdaとAPI Gatewayの構築・デプロイ |
| **AWS SDK** | boto3 | 最新版 | PythonからAWSサービス(DynamoDB)を操作 |
| **コンピュート** | AWS Lambda | - | APIリクエスト処理実行環境 |
| **APIゲートウェイ**| AWS API Gateway | - | RESTful APIとしての公開 |
| **データベース**| AWS DynamoDB | - | タスクデータの永続化ストア |

## 環境構築とデプロイ (Setup & Deployment)

1.  **Chaliceのインストール:**
    ```bash
    pip install chalice
    ```

2.  **AWS認証情報の設定:**
    AWS CLIなどを利用し、`~/.aws/credentials` にアクセスキーなどを設定済みであることを確認してください。

3.  **プロジェクトファイルの配置:**
    `app.py`、`requirements.txt`、`.chalice/config.json` を適切に配置します。

4.  **デプロイ実行:**
    ```bash
    chalice deploy
    ```
    デプロイ後に出力される `Rest API URL` が、APIのエンドポイントになります。

## APIエンドポイント (API Endpoints)

ベースURL: `[デプロイ結果の Rest API URL]/api`

| パス | メソッド | 概要 | リクエストボディ例 |
| :--- | :--- | :--- | :--- |
| `/tasks` | POST | 新規タスクの作成 | `{"description": "新しいタスク", "completed": false}` |
| `/tasks` | GET | 全てのタスクを取得 | なし |
| `/tasks/{task_id}` | GET | 特定タスクの詳細を取得 | なし |
| `/tasks/{task_id}` | PUT | 特定タスクの情報を更新 | `{"completed": true}` |
| `/tasks/{task_id}` | DELETE | 特定タスクを削除 | なし |