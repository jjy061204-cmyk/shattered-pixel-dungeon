/*
 * Shattered Pixel Dungeon 모드: 도박사의 카드를 자신에게 썼을 때의 전용 버프 (메이저 아르카나 + 조커)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

//카드마다 따로 붙는 버프 (서로 다른 카드는 함께 걸리고, 같은 카드는 시간만 새로 채움)
// 수치는 정해진 기획이 없어 임의로 정함
public abstract class ArcanaBuff extends Buff {

	//buffs.png·large_buffs.png의 88번 칸부터 카드 순서대로 그려 둠 (조커 '불운'은 조커 그림을 붉게)
	public static final int ICON_BASE = 88;

	{
		type = buffType.POSITIVE;
		announced = true;
	}

	protected float left;

	public abstract GamblerDeck.Card card();
	public abstract float duration();

	public void reset(){
		left = Math.max( left, duration() );
	}

	@Override
	public boolean act() {
		tick();
		left -= TICK;
		spend( TICK );
		if (left <= 0) detach();
		return true;
	}

	//매 턴 효과 (없으면 그대로)
	protected void tick(){}

	@Override
	public int icon() {
		return ICON_BASE + card().ordinal();
	}

	@Override
	public float iconFadePercent() {
		return Math.max( 0, (duration() - left) / duration() );
	}

	@Override
	public String iconTextDisplay() {
		return Integer.toString( (int) left );
	}

	protected String key(){
		return card().name().toLowerCase( java.util.Locale.ENGLISH );
	}

	@Override
	public String name() {
		return Messages.get( ArcanaBuff.class, key() );
	}

	@Override
	public String desc() {
		return Messages.get( ArcanaBuff.class, key() + "_desc" ) + "\n\n" + Messages.get( ArcanaBuff.class, "left", dispTurns( left ) );
	}

	private static final String LEFT = "left";
	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( LEFT, left );
	}
	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		left = bundle.getFloat( LEFT );
	}

	//카드 → 버프를 걸어 줌
	public static <T extends ArcanaBuff> T give( Char ch, Class<T> cls ){
		T b = Buff.affect( ch, cls );
		b.reset();
		//모드: 도박사 축배·올인 — 이번 카드의 버프 지속이 늘어남
		if (GamblerDeck.effectMult > 1f) b.left = Math.max( b.left, b.duration() * GamblerDeck.effectMult );
		return b;
	}

	// ── 영웅 계산에 끼어드는 값 (Hero에서 부름) ──
	public static float speedMult( Char ch ){
		float m = 1f;
		if (ch.buff( Fool.class ) != null) m *= 2f;
		if (ch.buff( Chariot.class ) != null) m *= 1.5f;
		if (ch.buff( World.class ) != null) m *= 1.25f;
		return m;
	}
	public static float accuracyMult( Char ch ){
		float m = 1f;
		if (ch.buff( HighPriestess.class ) != null) m *= 1.25f;
		if (ch.buff( Hierophant.class ) != null) m *= 1.3f;
		if (ch.buff( Bust.class ) != null) m *= 0.7f;
		if (ch.buff( ChipBoon.Black.class ) != null) m *= 1.5f;
		return m;
	}
	public static float evasionMult( Char ch ){
		float m = 1f;
		if (ch.buff( Hierophant.class ) != null) m *= 1.3f;
		if (ch.buff( Moon.class ) != null) m *= 2f;
		if (ch.buff( ChipBoon.Black.class ) != null) m *= 1.5f;
		return m;
	}
	public static float damageMult( Char ch ){
		float m = 1f;
		if (ch.buff( Chariot.class ) != null) m *= 1.2f;
		if (ch.buff( Strength.class ) != null) m *= 1.4f;
		if (ch.buff( HangedMan.class ) != null) m *= 0.8f;
		if (ch.buff( Devil.class ) != null) m *= 1.3f;
		if (ch.buff( World.class ) != null) m *= 1.2f;
		if (ch.buff( ChipBoon.Red.class ) != null) m *= 1.3f;
		return m;
	}
	public static float takenMult( Char ch ){
		float m = 1f;
		if (ch.buff( Emperor.class ) != null) m *= 0.75f;
		if (ch.buff( HangedMan.class ) != null) m *= 0.6f;
		if (ch.buff( Devil.class ) != null) m *= 1.15f;
		if (ch.buff( World.class ) != null) m *= 0.8f;
		if (ch.buff( ChipBoon.Blue.class ) != null) m *= 0.75f;
		return m;
	}
	public static float stealthBonus( Char ch ){
		return ch.buff( Hermit.class ) != null ? 10f : 0f;
	}
	//카드덱에서 부름
	public static float cardDamageMult( Char ch ){
		float m = 1f;
		if (ch.buff( Magician.class ) != null) m *= 1.5f;
		return m;
	}
	public static float deckRechargeMult( Char ch ){
		return ch.buff( Star.class ) != null ? 3f : 1f;
	}
	//대박: 카드를 써도 25% 확률로 충전이 줄지 않음
	public static boolean freeCard( Char ch ){
		return ch.buff( Jackpot.class ) != null && Random.Int( 4 ) == 0;
	}

	//때린 뒤: 연인(흡혈) · 죽음(처형) · 태양(불붙임) · 탑(곁의 적에게 번개)
	public static void onHeroHit( Hero hero, Char enemy, int damage ){
		if (enemy == null || damage <= 0) return;
		boolean boss = enemy.properties().contains( Char.Property.BOSS ) || enemy.properties().contains( Char.Property.MINIBOSS );
		if (hero.buff( Lovers.class ) != null){
			int heal = Math.max( 1, Math.round( damage * 0.25f ) );
			heal = Math.min( heal, hero.HT - hero.HP );
			if (heal > 0){
				hero.HP += heal;
				hero.sprite.showStatus( CharSprite.POSITIVE, Integer.toString( heal ) );
			}
		}
		if (hero.buff( Death.class ) != null && !boss && enemy.isAlive() && enemy.HP - damage > 0 && enemy.HP - damage <= enemy.HT * 0.15f){
			if (enemy.sprite != null) enemy.sprite.emitter().burst( ShadowParticle.UP, 6 );
			Buff.affect( enemy, DeathMarked.class );
		}
		if (hero.buff( Sun.class ) != null && Random.Int( 4 ) == 0 && enemy.isAlive()){
			Buff.affect( enemy, Burning.class ).reignite( enemy );
		}
		if (hero.buff( Tower.class ) != null){
			for (int n : PathFinder.NEIGHBOURS8){
				Char o = Actor.findChar( enemy.pos + n );
				if (o != null && o != hero && o != enemy && o.alignment == Char.Alignment.ENEMY){
					o.damage( Math.max( 1, Math.round( damage * 0.3f ) ), new GamblerDeck() );
					if (enemy.sprite != null && o.sprite != null) enemy.sprite.parent.add( new Lightning( enemy.sprite.center(), o.sprite.center(), null ) );
					break;
				}
			}
		}
	}

	//맞은 뒤: 정의 (받은 근접 피해의 절반을 되돌려 줌)
	public static void onHeroDefended( Hero hero, Char enemy, int damage ){
		if (enemy == null || damage <= 0 || hero.buff( Justice.class ) == null) return;
		if (Dungeon.level.adjacent( hero.pos, enemy.pos ) && enemy.isAlive()){
			enemy.damage( Math.max( 1, damage / 2 ), new GamblerDeck() );
			if (enemy.sprite != null) enemy.sprite.flash();
		}
	}

	//쓰러질 때: 심판 (생명력 30%로 한 번 되살아남)
	public static boolean tryRevive( Hero hero ){
		Judgement j = hero.buff( Judgement.class );
		if (j == null) return false;
		j.detach();
		hero.HP = Math.max( 1, Math.round( hero.HT * 0.3f ) );
		Buff.prolong( hero, Invulnerability.class, 2f );
		hero.sprite.emitter().burst( Speck.factory( Speck.LIGHT ), 10 );
		hero.sprite.showStatus( CharSprite.POSITIVE, Messages.get( ArcanaBuff.class, "revived" ) );
		GLog.p( Messages.get( ArcanaBuff.class, "revived_log" ) );
		return true;
	}

	// ── 카드별 버프 ──
	public static class Fool extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.FOOL; }
		public float duration(){ return 10; }
	}
	public static class Magician extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.MAGICIAN; }
		public float duration(){ return 15; }
	}
	public static class HighPriestess extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.HIGH_PRIESTESS; }
		public float duration(){ return 20; }
		@Override protected void tick(){
			Buff.prolong( target, MindVision.class, 2f );
		}
	}
	public static class Empress extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.EMPRESS; }
		public float duration(){ return 15; }
		private float acc = 0;
		@Override protected void tick(){
			if (target.HP < target.HT){
				acc += target.HT * 0.02f;
				int h = (int) acc; acc -= h;
				if (h > 0) target.HP = Math.min( target.HT, target.HP + h );
			}
		}
	}
	public static class Emperor extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.EMPEROR; }
		public float duration(){ return 15; }
	}
	public static class Hierophant extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.HIEROPHANT; }
		public float duration(){ return 15; }
	}
	public static class Lovers extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.LOVERS; }
		public float duration(){ return 15; }
	}
	public static class Chariot extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.CHARIOT; }
		public float duration(){ return 10; }
	}
	public static class Strength extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.STRENGTH; }
		public float duration(){ return 10; }
	}
	public static class Hermit extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.HERMIT; }
		public float duration(){ return 15; }
	}
	public static class Justice extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.JUSTICE; }
		public float duration(){ return 15; }
	}
	public static class HangedMan extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.HANGED_MAN; }
		public float duration(){ return 10; }
	}
	public static class Death extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.DEATH; }
		public float duration(){ return 10; }
	}
	public static class Temperance extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.TEMPERANCE; }
		public float duration(){ return 20; }
		private float acc = 0;
		@Override protected void tick(){
			for (Buff b : target.buffs()){
				if (b.type == buffType.NEGATIVE && !(b instanceof ArcanaBuff) && !(b instanceof Hunger)) b.detach();
			}
			if (target.HP < target.HT){
				acc += target.HT * 0.01f;
				int h = (int) acc; acc -= h;
				if (h > 0) target.HP = Math.min( target.HT, target.HP + h );
			}
		}
	}
	public static class Devil extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.DEVIL; }
		public float duration(){ return 10; }
	}
	public static class Tower extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.TOWER; }
		public float duration(){ return 10; }
	}
	public static class Star extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.STAR; }
		public float duration(){ return 20; }
	}
	public static class Moon extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.MOON; }
		public float duration(){ return 10; }
	}
	public static class Sun extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.SUN; }
		public float duration(){ return 20; }
		private float acc = 0;
		@Override protected void tick(){
			Buff.prolong( target, Light.class, 2f );
			if (target.HP < target.HT){
				acc += target.HT * 0.01f;
				int h = (int) acc; acc -= h;
				if (h > 0) target.HP = Math.min( target.HT, target.HP + h );
			}
		}
	}
	public static class Judgement extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.JUDGEMENT; }
		public float duration(){ return 50; }
	}
	public static class World extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.WORLD; }
		public float duration(){ return 10; }
	}
	public static class Jackpot extends ArcanaBuff {
		public GamblerDeck.Card card(){ return GamblerDeck.Card.JOKER; }
		public float duration(){ return 15; }
		@Override protected String key(){ return "jackpot"; }
	}
	public static class Bust extends ArcanaBuff {
		{ type = buffType.NEGATIVE; }
		public GamblerDeck.Card card(){ return GamblerDeck.Card.JOKER; }
		public float duration(){ return 10; }
		@Override protected String key(){ return "bust"; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.35f, 0.35f ); }
	}

	//죽음의 낫: 다음 턴이 오기 전에 처형 (때린 피해가 들어간 뒤 처리하려고 따로 둠)
	public static class DeathMarked extends Buff {
		{ type = buffType.NEGATIVE; }
		@Override
		public boolean act() {
			if (target.isAlive()) target.damage( target.HP, new GamblerDeck() );
			detach();
			return true;
		}
	}
}
