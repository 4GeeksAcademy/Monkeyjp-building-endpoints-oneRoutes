from flask import Flask, request, jsonify, url_for, Blueprint
from models import db, User, Character

api = Blueprint('api', __name__)


#User routes

@api.route("/users", methods=["GET"])
def get_users():
    users = User.query.all()
    return jsonify([user.serialize() for user in users]), 200


@api.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.serialize()), 200


@api.route("users/", methods=["POST"])
def create_user():
    data = request.get_json()
    if not data.get("email") or not data.get("password"):
        return jsonify({"error": "Email and password are required"}), 400

    new_user = User(
        email=data["email"],
        password=data["password"]
    )
    #ESTAMOS CREANDO UN NUEVO OBJETO CON LA ESTRUCTURA DEL MODELO User
    db.session.add(new_user)
    # db.session.add(obj) → le dices a SQLAlchemy:
    # "Este objeto nuevo o modificado quiero que lo guardes en la base de datos en el próximo commit"
    # No hace nada en la base de datos inmediatamente; solo marca el objeto para insertarlo o actualizarlo.

    db.session.commit()
    # db.session.commit() → le dices:
    # "Ahora guarda definitivamente todos los cambios pendientes en la base de datos en una sola transacción".

    return jsonify(new_user.serialize()), 201


#Favorites routes

@api.route('/<int:user_id>/favorite/<int:character_id>', methods=['POST'])
def add_favorite(user_id, character_id):
    user = db.session.get(User, user_id)
    character = db.session.get(Character, character_id)

    if not user or not character:
        return jsonify({"error": "User or character not found"}), 404

    if character in user.favorites:
        return jsonify({"message": "Character already in favorites"}), 409
    
    user.favorites.append(character)
    # el usuario es una entidad con modelo propio (User).
    # En cambio, favorites_table no es un modelo, es solo una tabla auxiliar que SQLAlchemy manipula internamente según 
    # cambies las listas de relación (user.favorites, character.favorited_by).
    db.session.commit()  

    return jsonify(user.serialize()), 200

@api.route('/<int:user_id>/favorite/<int:character_id>', methods=['DELETE'])
def remove_favorite(user_id, character_id):
    user = db.session.get(User, user_id)
    character = db.session.get(Character, character_id)

    if not user or not character:
        return jsonify({"error": "User or character not found"}), 404

    if character in user.favorites:
        user.favorites.remove(character)
        db.session.commit()

    return jsonify(user.serialize()), 200


@api.route('/<int:user_id>/favorites', methods=['GET'])
def get_favorites(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    favorites = [c.serialize() for c in user.favorites]
    return jsonify(favorites), 200

