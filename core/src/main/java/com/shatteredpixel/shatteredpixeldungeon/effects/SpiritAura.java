/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 정령이 깃든 장비를 장착한 영웅 둘레의 이펙트
 *  - 상급 정령(운디네·샐러맨더·노움·실피드): 작은 정령 빛방울이 영웅 둘레를 맴돌며 정령다운 입자를 흘림
 *    (뒤로 돌아갈 땐 작고 흐리게 — 원작 유령 동료처럼 은은하게)
 *  - 강한 정령(화염·서리·전기·혼돈·룬): 몸에서 그 에너지가 천천히 피어오름 (원작 연소·냉기 상태 표시처럼)
 * Hero.act 에서 매 턴 refresh — 장비가 바뀌거나 층을 옮겨 그림이 새로 만들어지면 다시 꾸림
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.EarthParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.WindParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.SpiritGlyph;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand.Spirit;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.SpiritEnchant;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.glwrap.Blending;
import com.watabou.noosa.Game;
import com.watabou.noosa.Gizmo;
import com.watabou.noosa.Image;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.LinkedHashSet;

public class SpiritAura {

	private static CharSprite owner;
	private static String key = "";
	private static final ArrayList<Gizmo> parts = new ArrayList<>();

	public static void refresh( Hero hero ){
		if (hero == null || hero.sprite == null || hero.sprite.parent == null) return;

		LinkedHashSet<Spirit> spirits = new LinkedHashSet<>();
		if (hero.belongings.weapon() instanceof Weapon){
			Weapon.Enchantment e = ((Weapon) hero.belongings.weapon()).enchantment;
			if (e instanceof SpiritEnchant){
				spirits.add( ((SpiritEnchant) e).spirit );
				if (((SpiritEnchant) e).spirit2 != null) spirits.add( ((SpiritEnchant) e).spirit2 );
			}
		}
		Armor a = hero.belongings.armor();
		if (a != null && a.glyph instanceof SpiritGlyph){
			spirits.add( ((SpiritGlyph) a.glyph).spirit );
			if (((SpiritGlyph) a.glyph).spirit2 != null) spirits.add( ((SpiritGlyph) a.glyph).spirit2 );
		}

		ArrayList<Spirit> greater = new ArrayList<>(), energy = new ArrayList<>();
		for (Spirit s : spirits){
			if (s.greater) greater.add( s );
			else if (shown( s )) energy.add( s );
		}
		String k = greater.toString() + energy.toString();

		boolean alive = true;
		for (Gizmo g : parts) if (g.parent == null) alive = false;
		if (owner == hero.sprite && k.equals( key ) && alive) return;

		clear();
		owner = hero.sprite;
		key = k;
		if (greater.isEmpty() && energy.isEmpty()) return;

		for (int i = 0; i < greater.size(); i++){
			Wisp w = new Wisp( owner, greater.get( i ), 6.2832f * i / greater.size() );
			owner.parent.add( w );
			parts.add( w );
		}
		for (Spirit s : energy){
			Emitter e = GameScene.emitter();
			if (e == null) continue;
			e.pos( owner );
			e.pour( s.particle(), interval( s ) );
			parts.add( e );
		}
	}

	public static void clear(){
		for (Gizmo g : parts){
			if (g instanceof Emitter) ((Emitter) g).on = false;
			else g.killAndErase();
		}
		parts.clear();
		key = "";
		owner = null;
	}

	//몸에서 에너지가 피어오르는 강한 정령
	private static boolean shown( Spirit s ){
		switch (s){
			case FLAME: case FROST: case SHOCK: case CHAOS: case RUNE: return true;
			default: return false;
		}
	}

	private static float interval( Spirit s ){
		switch (s){
			case FLAME: return 0.22f;
			case SHOCK: return 0.45f;
			default:    return 0.32f;
		}
	}

	//상급 정령의 빛방울이 맴돌며 흘리는 입자
	private static Emitter.Factory trail( Spirit s ){
		switch (s){
			case UNDINE:     return FlowParticle.FACTORY;
			case SALAMANDER: return FlameParticle.FACTORY;
			case GNOME:      return EarthParticle.SMALL;
			case SYLPH: default: return WindParticle.FACTORY;
		}
	}

	//영웅 둘레를 납작한 타원으로 맴도는 정령 빛방울
	public static class Wisp extends Image {

		private final CharSprite center;
		private final Spirit spirit;
		private final Emitter tail;
		private float t;
		private final float a0, speed;

		Wisp( CharSprite center, Spirit s, float a0 ){
			super( SpiritRite.TEX, 144, 16, 16, 16 );
			this.center = center;
			this.spirit = s;
			this.a0 = a0;
			speed = s == Spirit.SYLPH ? 3.2f : s == Spirit.GNOME ? 1.4f : 2.1f;
			t = Random.Float( 2f );
			origin.set( width / 2f, height / 2f );
			hardlight( s.color );
			tail = GameScene.emitter();
			if (tail != null) tail.autoKill = false;
			if (tail != null) tail.pour( trail( s ), s == Spirit.SALAMANDER ? 0.12f : 0.2f );
		}

		@Override
		public void update() {
			super.update();
			if (center.parent == null){
				if (tail != null) tail.on = false;
				killAndErase();
				return;
			}
			t += Game.elapsed;
			float a = a0 + t * speed;
			PointF c = center.center();
			float r = Math.max( 8f, center.width() * 0.6f );
			float sin = (float) Math.sin( a );
			float bob = (float) Math.sin( t * 3.1f ) * 1.2f;
			float px = c.x + (float) Math.cos( a ) * r;
			float py = c.y + 2f + sin * r * 0.38f + bob;
			//앞(아래쪽)을 지날 땐 크고 밝게, 뒤를 지날 땐 작고 흐리게
			float front = (sin + 1f) / 2f;
			float flicker = spirit == Spirit.SALAMANDER ? Random.Float( 0.85f, 1f ) : 1f;
			scale.set( 0.32f + 0.14f * front );
			x = px - width / 2f;
			y = py - height / 2f;
			visible = center.visible;
			alpha( (0.4f + 0.6f * front) * flicker * Math.min( 1f, center.alpha() + 0.3f ) );
			if (tail != null){
				tail.pos( px, py );
				tail.on = visible;
			}
		}

		@Override
		public void kill() {
			super.kill();
			if (tail != null){
				tail.on = false;
				tail.autoKill = true;
			}
		}

		@Override
		public void draw() {
			Blending.setLightMode();
			super.draw();
			Blending.setNormalMode();
		}
	}
}
