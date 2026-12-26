package com.shatteredpixel.shatteredpixeldungeon.items.potions;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.MagusTalents;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.Elixir;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;

//마나 물약 (12-26, 사용자 요청): 마도사의 던전에만 다섯 층마다 하나씩 반드시 나옴 (Dungeon.manaNeeded).
//엘릭서를 물려받아 언제나 정체가 보이고 변환·재활용이 되지 않음
public class ManaPotion extends Elixir {

	{
		image = ItemSpriteSheet.MANA_POTION;

		unique = true;   //힘의 물약처럼 얼어 깨지지 않음
	}

	@Override
	protected void drink( Hero hero ){
		Mana m = Mana.of( hero );
		if (m == null){
			GLog.w( Messages.get( this, "not_magus" ) );
		} else if (m.current() >= m.max()){
			GLog.w( Messages.get( this, "full" ) );
		} else {
			super.drink( hero );
		}
	}

	@Override
	public void apply( Hero hero ){
		Mana m = Mana.of( hero );
		if (m == null) return;
		int before = m.current();
		m.gain( m.max() );
		hero.sprite.showStatus( MageFX.ARCANE, Messages.get( MagusTalents.class, "mana", m.current() - before ) );
		MageFX.circle( hero.sprite, null );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.2f );
		GLog.p( Messages.get( this, "restored" ) );
	}

	@Override
	protected int splashColor(){
		return 0x5CB8FF;
	}

	@Override
	public int value(){
		return 50 * quantity;
	}

	@Override
	public int energyVal(){
		return 10 * quantity;
	}
}
