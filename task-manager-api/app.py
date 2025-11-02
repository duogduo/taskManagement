from chalice import Chalice, NotFoundError
import boto3
import uuid
import datetime

# Chalice アプリケーションを初期化
app = Chalice(app_name='task-manager-api')

# DynamoDB リソースを設定
# Chalice の設定でテーブル名を指定するため、ここでは仮の名称で良いが、
# 環境変数やconfigファイルで管理するのが一般的
DYNAMODB_RESOURCE = boto3.resource('dynamodb')
DYNAMODB_TABLE_NAME = 'simple-task-manager'  # Chaliceの設定ファイルでこの名前のテーブルを作成する


# app.current_request.context.get('apiId') などを使って動的にすることも可能だが、
# シンプルにするためハードコーディング（または config.json に記述）

def get_app_db_table():
    """DynamoDB テーブルオブジェクトを取得するヘルパー関数"""
    return DYNAMODB_RESOURCE.Table(DYNAMODB_TABLE_NAME)


@app.route('/', methods=['GET'])
def index():
    """API の基本情報と使い方を返す"""
    return {'message': 'Simple Task Manager API',
            'endpoints': ['/tasks', '/tasks/{task_id}']}


##  タスクの作成 (Create)

@app.route('/tasks', methods=['POST'])
def create_task():
    """新しいタスクを作成する"""
    try:
        # リクエストボディからタスクデータを取得
        task_data = app.current_request.json_body

        # 必須フィールドのチェック
        if 'description' not in task_data:
            return {'error': 'Missing required field: description'}, 400

        table = get_app_db_table()

        # 新しいタスクの項目を構築
        task_id = str(uuid.uuid4())
        timestamp = datetime.datetime.now().isoformat()

        item = {
            'task_id': task_id,
            'description': task_data['description'],
            'completed': task_data.get('completed', False),  # デフォルトは False
            'created_at': timestamp,
            'updated_at': timestamp
        }

        # DynamoDB に保存
        table.put_item(Item=item)

        return {'task_id': task_id, 'status': 'created'}, 201

    except Exception as e:
        app.log.error(f"Error creating task: {e}")
        return {'error': 'Internal server error'}, 500


##  全タスクの取得 (Read All)

@app.route('/tasks', methods=['GET'])
def list_tasks():
    """全てのタスクリストを取得する"""
    try:
        table = get_app_db_table()
        # Scan 操作で全ての項目を取得（タスク数が少ない場合のみ推奨）
        response = table.scan()
        return response['Items']
    except Exception as e:
        app.log.error(f"Error listing tasks: {e}")
        return {'error': 'Internal server error'}, 500


##  特定タスクの取得 (Read One)

@app.route('/tasks/{task_id}', methods=['GET'])
def get_task(task_id):
    """特定のタスクIDの情報を取得する"""
    try:
        table = get_app_db_table()
        response = table.get_item(Key={'task_id': task_id})

        item = response.get('Item')
        if item is None:
            raise NotFoundError(f"Task with ID {task_id} not found")

        return item
    except NotFoundError as e:
        # Chalice の例外を使って 404 を返す
        raise e
    except Exception as e:
        app.log.error(f"Error getting task {task_id}: {e}")
        return {'error': 'Internal server error'}, 500


##  タスクの更新 (Update)

@app.route('/tasks/{task_id}', methods=['PUT'])
def update_task(task_id):
    """特定のタスクIDの情報を更新する"""
    try:
        task_data = app.current_request.json_body
        table = get_app_db_table()

        # 属性更新用の式を構築
        update_expression = ['SET']
        expression_attribute_values = {}

        if 'description' in task_data:
            update_expression.append('description = :d')
            expression_attribute_values[':d'] = task_data['description']

        if 'completed' in task_data:
            update_expression.append('completed = :c')
            expression_attribute_values[':c'] = task_data['completed']

        # 更新する項目がない場合はエラー
        if not expression_attribute_values:
            return {'error': 'No fields provided for update'}, 400

        # updated_at を更新
        timestamp = datetime.datetime.now().isoformat()
        update_expression.append('updated_at = :u')
        expression_attribute_values[':u'] = timestamp

        # カンマで区切って結合
        update_expression_string = ' '.join(update_expression).replace('SET ', 'SET ', 1).replace(', ', ',')

        # DynamoDB の更新操作を実行
        response = table.update_item(
            Key={'task_id': task_id},
            UpdateExpression=update_expression_string,
            ExpressionAttributeValues=expression_attribute_values,
            ReturnValues="UPDATED_NEW"  # 更新後の属性値を返す
        )

        return {'task_id': task_id, 'status': 'updated', 'attributes': response['Attributes']}

    except NotFoundError as e:
        raise e
    except Exception as e:
        app.log.error(f"Error updating task {task_id}: {e}")
        return {'error': 'Internal server error'}, 500


##  タスクの削除 (Delete)

@app.route('/tasks/{task_id}', methods=['DELETE'])
def delete_task(task_id):
    """特定のタスクIDのタスクを削除する"""
    try:
        table = get_app_db_table()

        # 項目を削除
        table.delete_item(Key={'task_id': task_id})

        return {'task_id': task_id, 'status': 'deleted'}
    except Exception as e:
        app.log.error(f"Error deleting task {task_id}: {e}")
        return {'error': 'Internal server error'}, 500