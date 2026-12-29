/*
 * Shattered Pixel Dungeon 모드: 도박사의 카드덱
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Adrenaline;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ArcanaBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ArtifactRecharge;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barkskin;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bless;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Healing;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hex;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Levitation;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Light;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MindVision;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Recharging;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Regeneration;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Shadows;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.exotic.PotionOfCleansing;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfEnergy;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.QuickSlotButton;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.shatteredpixel.shatteredpixeldungeon.effects.CardFX;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndDeckCards;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

//도박사 전용 카드덱. 충전 1을 써서 덱에서 카드 한 장을 무작위로 뽑아 던짐
// - 적(또는 빈 칸 너머의 적)에게: 카드마다 다른 특수효과·속성 피해. 피해는 영웅 레벨에 비례
// - 자기 자신(영웅 칸)을 고르면: 카드마다 다른 버프
// - 처음 충전 최대치 5, 다른 유물처럼 천천히 다시 참(30턴에 1장). 카드를 던질수록 덱이 자라 최대치가 늘고 피해·충전 속도가 오름
public class GamblerDeck extends Artifact {

	public static final String AC_DRAW = "DRAW";
	public static final String AC_CARDS = "CARDS";

	public static final int BASE_CAP = 5;

	{
		image = ItemSpriteSheet.GAMBLER_DECK;

		exp = 0;
		levelCap = 10;

		charge = BASE_CAP;
		partialCharge = 0;
		chargeCap = BASE_CAP;

		defaultAction = AC_DRAW;

		unique = true;
		bones = false;
	}

	//메이저 아르카나 22장 (0 바보 ~ 21 세계) + 조커
	public enum Card {
		FOOL, MAGICIAN, HIGH_PRIESTESS, EMPRESS, EMPEROR, HIEROPHANT, LOVERS, CHARIOT, STRENGTH, HERMIT,
		WHEEL, JUSTICE, HANGED_MAN, DEATH, TEMPERANCE, DEVIL, TOWER, STAR, MOON, SUN, JUDGEMENT, WORLD,
		JOKER;

		public String title(){ return Messages.get( GamblerDeck.class, "card_" + name().toLowerCase( java.util.Locale.ENGLISH ) ); }
		public String enemyDesc(){ return Messages.get( GamblerDeck.class, "card_" + name().toLowerCase( java.util.Locale.ENGLISH ) + "_enemy" ); }
		public String selfDesc(){ return Messages.get( GamblerDeck.class, "card_" + name().toLowerCase( java.util.Locale.ENGLISH ) + "_self" ); }
		//맞을 때 화면이 흔들리는 센 카드
		public boolean strong(){
			switch (this){
				case MAGICIAN: case STRENGTH: case JUSTICE: case DEATH: case TOWER: case STAR: case WORLD: case JOKER: return true;
				default: return false;
			}
		}
		//카드 이름이 머리 위에 뜰 때의 색
		public int color(){
			switch (this){
				case DEVIL: case SUN: case TOWER: return 0xFF8844;
				case TEMPERANCE: case HIGH_PRIESTESS: case MOON: return 0x88CCFF;
				case EMPRESS: case HERMIT: case DEATH: return 0x88DD66;
				case JOKER: return 0xFF66CC;
				default: return 0xFFDD88;
			}
		}
	}

	//던지는 카드 그림 (날아가는 모습에만 씀)
	public static class ThrownCard extends Item {
		{
			image = ItemSpriteSheet.TAROT_CARD;
		}
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		if (isEquipped( hero ) && !cursed && hero.buff( MagicImmune.class ) == null) actions.add( AC_DRAW );
		actions.add( AC_CARDS );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (action.equals( AC_CARDS )){
			GameScene.show( new WndDeckCards( this ) );
			return;
		}
		if (hero.buff( MagicImmune.class ) != null) return;
		if (action.equals( AC_DRAW )){
			if (!isEquipped( hero )) GLog.i( Messages.get( Artifact.class, "need_to_equip" ) );
			else if (cursed) GLog.i( Messages.get( this, "cursed" ) );
			else if (charge < 1) GLog.i( Messages.get( this, "no_charge" ) );
			else {
				usesTargeting = true;
				GameScene.selectCell( thrower );
			}
		}
	}

	@Override
	public int targetingPos( Hero user, int dst ) {
		if (dst == user.pos) return dst;
		return new Ballistica( user.pos, dst, Ballistica.PROJECTILE ).collisionPos;
	}

	//피해: 영웅 레벨에 비례 (1레벨 2~5, 30레벨 16~34), 덱 단계마다 +6%
	public int cardDamage( Hero hero ){
		int lvl = hero.lvl;
		int dmg = Random.NormalIntRange( 1 + lvl / 2, 4 + lvl );
		return Math.round( dmg * (1f + 0.06f * level()) * ArcanaBuff.cardDamageMult( hero ) );
	}

	//다시 차는 데 드는 턴: 다른 유물 수준으로 30턴에 1장, 덱 단계마다 1.5턴씩 빨라짐 (최대 +10: 15턴)
	public float turnsPerCharge(){
		return Math.max( 15f, 30f - 1.5f * level() );
	}

	private final CellSelector.Listener thrower = new CellSelector.Listener() {
		@Override
		public void onSelect( Integer cell ) {
			if (cell == null) return;
			final Hero hero = Dungeon.hero;
			if (charge < 1) return;
			final Card card = Random.element( Card.values() );
			if (!ArcanaBuff.freeCard( hero )) charge--;
			//모드: 도박사 축배 · 올인 (마지막 한 장)
			final float mult = com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.cardEffectMult( hero, charge == 0 );
			gainExp();
			Invisibility.dispel();
			Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.3f );
			if (cell == hero.pos){
				hero.sprite.operate( hero.pos );
				showCard( hero, card );
				CardFX.onSelf( hero.sprite, card.color() );
				effectMult = mult;
				selfEffect( hero, card );
				effectMult = 1f;
				updateQuickslot();
				hero.spendAndNext( 1f );
				return;
			}
			final Ballistica path = new Ballistica( hero.pos, cell, Ballistica.PROJECTILE );
			final int dest = path.collisionPos;
			hero.sprite.zap( dest );
			hero.busy();
			showCard( hero, card );
			final MissileSprite missile = (MissileSprite) hero.sprite.parent.recycle( MissileSprite.class );
			missile.reset( hero.sprite, dest, new ThrownCard(), new Callback() {
				@Override
				public void call() {
					Char target = Actor.findChar( dest );
					PointF at = (target != null && target.sprite != null) ? target.sprite.center()
							: DungeonTilemap.raisedTileCenterToWorld( dest );
					CardFX.onHit( hero.sprite.parent, at, card.color(), card.strong() && target != null );
					if (target != null && target != hero){
						effectMult = mult;
						enemyEffect( hero, target, card, path );
						effectMult = 1f;
					} else {
						CellEmitter.get( dest ).burst( Speck.factory( Speck.LIGHT ), 3 );
					}
					updateQuickslot();
					hero.spendAndNext( 1f );
				}
			} );
			CardFX.onThrow( hero.sprite, missile, card.color() );
		}

		@Override
		public String prompt() {
			return Messages.get( GamblerDeck.class, "prompt" );
		}
	};

	//모드: 도박사 전용 상점의 1회용 아르카나 카드 — 고른 카드를 덱 충전·경험 없이 씀 (자신을 누르면 자신에게)
	public void playChosen( final Hero hero, final Card card, final int cell ){
		Invisibility.dispel();
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.3f );
		if (cell == hero.pos){
			hero.sprite.operate( hero.pos );
			showCard( hero, card );
			CardFX.onSelf( hero.sprite, card.color() );
			selfEffect( hero, card );
			updateQuickslot();
			hero.spendAndNext( 1f );
			return;
		}
		final Ballistica path = new Ballistica( hero.pos, cell, Ballistica.PROJECTILE );
		final int dest = path.collisionPos;
		hero.sprite.zap( dest );
		hero.busy();
		showCard( hero, card );
		final MissileSprite missile = (MissileSprite) hero.sprite.parent.recycle( MissileSprite.class );
		missile.reset( hero.sprite, dest, new ThrownCard(), new Callback() {
			@Override
			public void call() {
				Char target = Actor.findChar( dest );
				PointF at = (target != null && target.sprite != null) ? target.sprite.center()
						: DungeonTilemap.raisedTileCenterToWorld( dest );
				CardFX.onHit( hero.sprite.parent, at, card.color(), card.strong() && target != null );
				if (target != null && target != hero){
					enemyEffect( hero, target, card, path );
				} else {
					CellEmitter.get( dest ).burst( Speck.factory( Speck.LIGHT ), 3 );
				}
				updateQuickslot();
				hero.spendAndNext( 1f );
			}
		} );
		CardFX.onThrow( hero.sprite, missile, card.color() );
	}

	private static void showCard( Hero hero, Card card ){
		hero.sprite.showStatus( card.color(), card.title() );
	}

	private void gainExp(){
		if (level() >= levelCap) return;
		exp++;
		//다음 단계까지: 6장, 이후 단계마다 2장씩 더 (총 약 180장이면 +10)
		int need = 6 + 2 * level();
		if (exp >= need){
			exp -= need;
			upgrade();
			GLog.p( Messages.get( this, "levelup" ) );
		}
	}

	@Override
	public Item upgrade() {
		super.upgrade();
		chargeCap = BASE_CAP + level();
		return this;
	}

	//모드: 이번 카드의 효과 배율 (축배·올인), 카드를 쓰는 동안만 1이 아님
	public static float effectMult = 1f;
	//모드: 상태 이상 지속 시간 배율 (마스터의 망가진 카드덱)
	public static float durMult = 1f;

	private static float dur( float turns ){
		return durMult == 1f ? turns : Math.max( 1f, turns * durMult );
	}

	//모드: 마스터의 망가진 카드덱이 적에게 던진 카드 (피해·지속 시간에 mult를 곱함)
	public void enemyCard( Hero hero, Char t, Card card, Ballistica path, float mult ){
		effectMult = mult;
		durMult = mult;
		try {
			enemyEffect( hero, t, card, path );
		} finally {
			effectMult = 1f;
			durMult = 1f;
		}
	}

	//충전 칸 (특성에서 씀)
	public int charges(){ return charge; }
	public int maxCharges(){ return cap(); }
	public void addCharges( int n ){
		charge = Math.min( cap(), charge + n );
		updateQuickslot();
	}

	private void hurt( Hero hero, Char target, float mult ){
		//모드: 축배·올인 배율, 도박사 연승
		mult *= effectMult * com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.streakMult( hero );
		int dmg = Math.max( 1, Math.round( cardDamage( hero ) * mult ) );
		target.damage( dmg, this );
		if (target.sprite != null) target.sprite.flash();
	}

	//── 적에게 던진 카드 (효과 수치는 정해진 기획이 없어 임의로 정함) ──
	private void enemyEffect( Hero hero, Char t, Card card, Ballistica path ){
		boolean boss = t.properties().contains( Char.Property.BOSS ) || t.properties().contains( Char.Property.MINIBOSS );
		switch (card){
			case FOOL:      //바보: 피해 + 어지러움
				hurt( hero, t, 1f ); Buff.prolong( t, Vertigo.class, dur( 5f ) ); break;
			case MAGICIAN:  //마법사: 강한 비전 피해
				hurt( hero, t, 1.4f ); t.sprite.emitter().burst( Speck.factory( Speck.STAR ), 6 ); break;
			case HIGH_PRIESTESS: //여사제: 피해 + 둔화
				hurt( hero, t, 1f ); Buff.prolong( t, Slow.class, dur( 4f ) ); break;
			case EMPRESS:   //여황제: 피해 + 덩굴 속박
				hurt( hero, t, 1f ); Buff.prolong( t, Roots.class, dur( 4f ) ); CellEmitter.get( t.pos ).burst( Speck.factory( Speck.WOOL ), 4 ); break;
			case EMPEROR:   //황제: 피해 + 약화
				hurt( hero, t, 1f ); Buff.prolong( t, Weakness.class, dur( 10f ) ); break;
			case HIEROPHANT: //교황: 피해 + 저주(명중·회피 하락)
				hurt( hero, t, 1f ); Buff.prolong( t, Hex.class, dur( 10f ) ); break;
			case LOVERS:    //연인: 약한 피해 + 매혹
				hurt( hero, t, 0.5f );
				if (t.isAlive()){ Charm c = Buff.affect( t, Charm.class, dur( boss ? 2f : 5f ) ); c.object = hero.id(); t.sprite.centerEmitter().start( Speck.factory( Speck.HEART ), 0.2f, 4 ); }
				break;
			case CHARIOT:   //전차: 피해 + 3칸 밀쳐냄
				hurt( hero, t, 1f );
				if (t.isAlive()){
					Ballistica tr = new Ballistica( t.pos, path.path.get( Math.min( path.dist + 3, path.path.size() - 1 ) ), Ballistica.MAGIC_BOLT );
					WandOfBlastWave.throwChar( t, tr, 3, true, true, this );
				}
				break;
			case STRENGTH:  //힘: 아주 강한 피해
				hurt( hero, t, 1.6f ); break;
			case HERMIT:    //은둔자: 피해 + 실명
				hurt( hero, t, 1f ); Buff.prolong( t, Blindness.class, dur( 5f ) ); break;
			case WHEEL:     //운명의 수레바퀴: 다른 카드 두 장의 효과가 연달아
				for (int i = 0; i < 2 && t.isAlive(); i++){
					Card c = randomPlain();
					showCard( hero, c );
					enemyEffect( hero, t, c, path );
				}
				break;
			case JUSTICE:   //정의: 내가 잃은 생명력이 많을수록 강한 피해 (최대 2배)
				hurt( hero, t, 1f + (hero.HT - hero.HP) / (float) hero.HT ); break;
			case HANGED_MAN://매달린 남자: 피해 + 마비 (보스는 짧게)
				hurt( hero, t, 0.8f ); if (t.isAlive()) Buff.prolong( t, Paralysis.class, dur( boss ? 1f : 3f ) ); break;
			case DEATH:     //죽음: 강한 피해, 보스가 아니고 생명력 20% 아래면 즉사
				hurt( hero, t, 1.3f );
				if (t.isAlive() && !boss && t.HP <= t.HT / 5){
					t.sprite.emitter().burst( ShadowParticle.UP, 8 );
					t.damage( t.HP, this );
				}
				break;
			case TEMPERANCE://절제: 냉기 피해 + 냉기
				hurt( hero, t, 1f ); if (t.isAlive()) Buff.prolong( t, Chill.class, dur( 5f ) ); break;
			case DEVIL:     //악마: 피해 + 중독 + 불구
				hurt( hero, t, 0.8f );
				if (t.isAlive()){ Buff.affect( t, Poison.class ).set( dur( 3 + hero.lvl / 3f ) ); Buff.prolong( t, Cripple.class, dur( 5f ) ); }
				break;
			case TOWER:     //탑: 번개 피해, 곁의 적에게 튀어 감
				hurt( hero, t, 1.3f );
				for (int n : PathFinder.NEIGHBOURS8){
					Char o = Actor.findChar( t.pos + n );
					if (o != null && o != hero && o.alignment != Char.Alignment.ALLY && o.alignment != hero.alignment){
						hurt( hero, o, 0.5f );
						t.sprite.parent.add( new Lightning( t.sprite.center(), o.sprite.center(), null ) );
					}
				}
				Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
				break;
			case STAR:      //별: 보이는 모든 적에게 별똥별 (절반 피해)
				for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
					if (m.alignment == Char.Alignment.ENEMY && Dungeon.level.heroFOV[m.pos]){
						hurt( hero, m, m == t ? 1f : 0.5f );
						if (m.sprite != null) m.sprite.emitter().burst( Speck.factory( Speck.STAR ), 3 );
					}
				}
				break;
			case MOON:      //달: 피해 + 공포
				hurt( hero, t, 0.8f ); if (t.isAlive()){ Terror tr = Buff.affect( t, Terror.class, dur( boss ? 2f : 8f ) ); tr.object = hero.id(); } break;
			case SUN:       //태양: 화염 피해 + 불붙음
				hurt( hero, t, 1.3f ); if (t.isAlive()) Buff.affect( t, Burning.class ).reignite( t ); break;
			case JUDGEMENT: //심판: 피해 + 취약 (받는 피해 증가)
				hurt( hero, t, 1.2f ); if (t.isAlive()) Buff.prolong( t, Vulnerable.class, dur( 8f ) ); break;
			case WORLD:     //세계: 대상과 2칸 안의 모든 적에게 피해
				hurt( hero, t, 1f );
				for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
					if (m != t && m.alignment == Char.Alignment.ENEMY && Dungeon.level.distance( m.pos, t.pos ) <= 2) hurt( hero, m, 0.7f );
				}
				CellEmitter.center( t.pos ).burst( Speck.factory( Speck.LIGHT ), 8 );
				break;
			case JOKER:     //조커: 도박. 피해 배율이 0~3배 중 무작위
				float m = Random.element( new Float[]{ 0f, 0.5f, 1f, 2f, 3f } );
				hero.sprite.showStatus( CharSprite.NEUTRAL, "x" + (m == 0.5f ? "0.5" : String.valueOf( (int) m )) );
				if (m > 0) hurt( hero, t, m );
				break;
		}
		if (t.isAlive()) artifactProc( t, visiblyUpgraded(), 1 );
	}

	//── 자신에게 쓴 카드: 카드마다 전용 버프 (ArcanaBuff) ──
	private void selfEffect( Hero hero, Card card ){
		int ht = hero.HT;
		switch (card){
			case FOOL:      ArcanaBuff.give( hero, ArcanaBuff.Fool.class ); break;
			case MAGICIAN:  ArcanaBuff.give( hero, ArcanaBuff.Magician.class ); break;
			case HIGH_PRIESTESS: ArcanaBuff.give( hero, ArcanaBuff.HighPriestess.class ); Buff.prolong( hero, MindVision.class, 2f ); Dungeon.observe(); break;
			case EMPRESS:   ArcanaBuff.give( hero, ArcanaBuff.Empress.class ); break;
			case EMPEROR:   ArcanaBuff.give( hero, ArcanaBuff.Emperor.class ); break;
			case HIEROPHANT:ArcanaBuff.give( hero, ArcanaBuff.Hierophant.class ); break;
			case LOVERS:    ArcanaBuff.give( hero, ArcanaBuff.Lovers.class ); break;
			case CHARIOT:   ArcanaBuff.give( hero, ArcanaBuff.Chariot.class ); break;
			case STRENGTH:  ArcanaBuff.give( hero, ArcanaBuff.Strength.class ); break;
			case HERMIT:    ArcanaBuff.give( hero, ArcanaBuff.Hermit.class ); break;
			case WHEEL:
				for (int i = 0; i < 2; i++){ Card c = randomPlain(); showCard( hero, c ); selfEffect( hero, c ); }
				break;
			case JUSTICE:   ArcanaBuff.give( hero, ArcanaBuff.Justice.class ); break;
			case HANGED_MAN:ArcanaBuff.give( hero, ArcanaBuff.HangedMan.class ); break;
			case DEATH:     //죽음: 곁의 적에게 그림자 피해 + 처형의 낫
				for (int n : PathFinder.NEIGHBOURS8){
					Char o = Actor.findChar( hero.pos + n );
					if (o != null && o.alignment == Char.Alignment.ENEMY){ hurt( hero, o, 0.8f ); o.sprite.emitter().burst( ShadowParticle.UP, 5 ); }
				}
				ArcanaBuff.give( hero, ArcanaBuff.Death.class );
				break;
			case TEMPERANCE:ArcanaBuff.give( hero, ArcanaBuff.Temperance.class ); break;
			case DEVIL:     //악마의 계약: 생명력 15%를 내고 카드 3장 + 계약
				selfCost( hero, 0.15f );
				charge = Math.min( cap(), charge + 3 );
				ArcanaBuff.give( hero, ArcanaBuff.Devil.class );
				break;
			case TOWER:     //탑: 곁의 적을 2턴 기절 + 번개 사슬
				for (int n : PathFinder.NEIGHBOURS8){
					Char o = Actor.findChar( hero.pos + n );
					if (o != null && o.alignment == Char.Alignment.ENEMY) Buff.prolong( o, Paralysis.class, 2f );
				}
				Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
				ArcanaBuff.give( hero, ArcanaBuff.Tower.class );
				break;
			case STAR:      ArcanaBuff.give( hero, ArcanaBuff.Star.class ); break;
			case MOON:      ArcanaBuff.give( hero, ArcanaBuff.Moon.class ); break;
			case SUN:       ArcanaBuff.give( hero, ArcanaBuff.Sun.class ); Buff.detach( hero, Blindness.class ); break;
			case JUDGEMENT: ArcanaBuff.give( hero, ArcanaBuff.Judgement.class ); break;
			case WORLD:     ArcanaBuff.give( hero, ArcanaBuff.World.class ); break;
			case JOKER:     //조커: 반반 도박
				if (Random.Int( 2 ) == 0){
					heal( hero, Math.round( ht * 0.25f ) );
					charge = Math.min( cap(), charge + 2 );
					ArcanaBuff.give( hero, ArcanaBuff.Jackpot.class );
					hero.sprite.showStatus( CharSprite.POSITIVE, Messages.get( this, "jackpot" ) );
				} else {
					selfCost( hero, 0.1f );
					ArcanaBuff.give( hero, ArcanaBuff.Bust.class );
					hero.sprite.showStatus( CharSprite.NEGATIVE, Messages.get( this, "bust" ) );
				}
				break;
		}
		hero.sprite.emitter().burst( Speck.factory( Speck.LIGHT ), 4 );
	}

	//자기 생명력을 냄: 절대 쓰러지지 않게 1은 남김
	private static void selfCost( Hero hero, float frac ){
		int amt = Math.min( hero.HP - 1, Math.max( 1, Math.round( hero.HP * frac ) ) );
		if (amt <= 0) return;
		hero.HP -= amt;
		hero.sprite.showStatus( CharSprite.NEGATIVE, Integer.toString( amt ) );
		hero.sprite.flash();
	}

	private static void heal( Hero hero, int amt ){
		if (amt <= 0) return;
		hero.HP = Math.min( hero.HT, hero.HP + amt );
		hero.sprite.showStatus( CharSprite.POSITIVE, Integer.toString( amt ) );
		hero.sprite.emitter().burst( Speck.factory( Speck.HEALING ), 3 );
	}

	//수레바퀴·조커가 아닌 카드 한 장
	private static Card randomPlain(){
		Card c;
		do { c = Random.element( Card.values() ); } while (c == Card.WHEEL || c == Card.JOKER);
		return c;
	}

	@Override
	public String desc() {
		String d = super.desc();
		if (isEquipped( Dungeon.hero )){
			d += "\n\n" + Messages.get( this, "stats", 1 + Dungeon.hero.lvl / 2, 4 + Dungeon.hero.lvl,
					Math.round( 6 * level() ), Messages.decimalFormat( "#.#", turnsPerCharge() ) );
		}
		return d + "\n\n" + Messages.get( this, "cards_hint" );
	}

	@Override
	protected ArtifactBuff passiveBuff() {
		return new DeckRecharge();
	}

	@Override
	public void charge( Hero target, float amount ) {
		if (cursed || target.buff( MagicImmune.class ) != null) return;
		if (charge < cap()){
			partialCharge += 0.5f * amount;
			while (partialCharge >= 1f && charge < cap()){ partialCharge--; charge++; }
			if (charge >= cap()) partialCharge = 0;
			updateQuickslot();
		}
	}

	public class DeckRecharge extends ArtifactBuff {
		@Override
		public boolean act() {
			if (charge < cap() && !cursed && target.buff( MagicImmune.class ) == null && Regeneration.regenOn()){
				partialCharge += rate( target ) * ArcanaBuff.deckRechargeMult( target ) / turnsPerCharge();
				while (partialCharge >= 1f && charge < cap()){
					partialCharge--;
					charge++;
					if (charge == cap()) partialCharge = 0;
				}
				updateQuickslot();
			}
			spend( TICK );
			return true;
		}
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		chargeCap = BASE_CAP + level();
		charge = Math.min( cap(), bundle.getInt( "charge" ) );
	}
}
